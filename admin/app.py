from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os
from werkzeug.utils import secure_filename
from pathlib import Path
import sys
import asyncio
import threading
import requests
import json
from typing import List

# Загружаем переменные окружения
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # Если dotenv не установлен, продолжаем без него
    pass

# Only import bot dependencies when needed to avoid conflicts
logs = None
try:
    import logging
    logs = logging.getLogger(__name__)
    logging.basicConfig(level=logging.INFO)
except:
    pass

UPLOAD_FOLDER = Path(__file__).parent / 'static' / 'uploads'
# Расширенная поддержка медиа-файлов
ALLOWED_EXTENSIONS = {
    # Изображения
    'png', 'jpg', 'jpeg', 'webp',
    # GIF анимации
    'gif',
    # Видео форматы
    'mp4', 'mov', 'avi', 'mkv', 'webm'
}

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, id):
        self.id = id

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'supersecretkey')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Пожалуйста, войдите для доступа к этой странице.'

@login_manager.user_loader
def load_user(user_id):
    return User(user_id)

# Hardcoded credentials (in production, use a database)
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'password')

# Определение типов файлов для корректной обработки
def get_media_type(file_path: str) -> str:
    """Определяет тип медиа-файла по расширению"""
    ext = Path(file_path).suffix.lower().replace('.', '')
    if ext in {'png', 'jpg', 'jpeg', 'webp'}:
        return 'photo'
    elif ext == 'gif':
        return 'animation'  # GIF как анимация в Telegram
    elif ext in {'mp4', 'mov', 'avi', 'mkv', 'webm'}:
        return 'video'
    return 'photo'  # по умолчанию

async def broadcast_message(title: str, description: str, media_paths: List[str]):
    """Broadcast message function that imports bot dependencies dynamically"""
    try:
        # Import bot dependencies only when needed
        sys.path.append(str(Path(__file__).parent.parent / 'bot'))
        from aiogram import Bot
        from aiogram.types import InputMediaPhoto, InputMediaVideo, InputMediaAnimation, FSInputFile
        from aiogram.client.default import DefaultBotProperties
        from config import BOT_TOKEN
        from db import get_all_users
        
        # Create a fresh bot instance for each broadcast to avoid session conflicts
        bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode='HTML'))
        
        try:
            users = get_all_users()
            if logs:
                logs.info(f'Начинаем рассылку для {len(users)} пользователей')
            
            text = ''
            if title:
                text += f'<b>{title}</b>\n\n'  # Добавляем двойной перенос после заголовка
            text += description
            
            # Добавляем детальное логирование HTML-контента
            if logs:
                logs.info(f'Сформированный HTML текст: {repr(text)}')
                logs.info(f'Длина HTML: {len(text)} символов')
            
            # Проверяем валидность HTML для Telegram
            if any(tag in text for tag in ['<p>', '<div>', '<span', '<br>']):
                if logs:
                    logs.warning(f'Обнаружены потенциально проблемные HTML-теги в тексте: {text}')

            semaphore = asyncio.Semaphore(4)
            success_count = 0
            error_count = 0

            async def send_to_user(user_id: int):
                nonlocal success_count, error_count
                async with semaphore:
                    try:
                        if media_paths and all(Path(media).exists() for media in media_paths):
                            # Отправка медиа файлов
                            try:
                                # Сортируем файлы по типам
                                photos_and_videos = []
                                gifs = []
                                
                                for media_path in media_paths:
                                    media_type = get_media_type(media_path)
                                    file_input = FSInputFile(media_path)
                                    
                                    if media_type == 'photo':
                                        photos_and_videos.append(InputMediaPhoto(media=file_input))
                                    elif media_type == 'video':
                                        photos_and_videos.append(InputMediaVideo(media=file_input))
                                    elif media_type == 'animation':
                                        gifs.append(file_input)
                                
                                # Отправляем фото и видео вместе (если есть)
                                if photos_and_videos:
                                    # Добавляем текст к первому медиа (если есть текст)
                                    if text.strip():
                                        photos_and_videos[0].caption = text
                                        photos_and_videos[0].parse_mode = 'HTML'
                                    
                                    await bot.send_media_group(chat_id=user_id, media=photos_and_videos)
                                    if logs:
                                        logs.info(f'Отправлена медиа-группа с {len(photos_and_videos)} файлами пользователю {user_id}')
                                
                                # Отправляем GIF отдельно (ограничение Telegram API)
                                for gif_file in gifs:
                                    caption = text.strip() if text.strip() and not photos_and_videos else None
                                    await bot.send_animation(
                                        chat_id=user_id, 
                                        animation=gif_file,
                                        caption=caption,
                                        parse_mode='HTML' if caption else None
                                    )
                                    if logs:
                                        logs.info(f'Отправлен GIF пользователю {user_id}')
                                
                                # Если только GIF и нет других медиа, то текст уже отправлен с GIF
                                # Иначе, если есть текст без медиа, отправим его отдельно
                                if text.strip() and not photos_and_videos and not gifs:
                                    await bot.send_message(chat_id=user_id, text=text, parse_mode='HTML')
                                    if logs:
                                        logs.info(f'Отправлен текст пользователю {user_id}')
                                
                                success_count += 1
                                    
                            except Exception as media_error:
                                if logs:
                                    logs.error(f'Ошибка отправки медиа пользователю {user_id}: {media_error}')
                                # Fallback: отправляем только текст
                                if text.strip():
                                    try:
                                        await bot.send_message(chat_id=user_id, text=text, parse_mode='HTML')
                                        if logs:
                                            logs.info(f'Отправлен fallback текст пользователю {user_id}')
                                        success_count += 1
                                    except Exception as text_error:
                                        if logs:
                                            logs.error(f'Ошибка fallback текста: {text_error}')
                                        raise media_error
                                else:
                                    raise media_error
                        elif text.strip():
                            # Только текст без медиа
                            try:
                                await bot.send_message(chat_id=user_id, text=text, parse_mode='HTML')
                                if logs:
                                    logs.info(f'Отправлен текст пользователю {user_id}')
                                success_count += 1
                            except Exception as text_error:
                                if logs:
                                    logs.error(f'Ошибка отправки HTML-текста пользователю {user_id}: {text_error}')
                                # Попробуем отправить без HTML-форматирования
                                try:
                                    import re
                                    clean_text = re.sub(r'<[^>]+>', '', text)
                                    await bot.send_message(chat_id=user_id, text=clean_text)
                                    if logs:
                                        logs.info(f'Отправлен очищенный текст пользователю {user_id}')
                                    success_count += 1
                                except Exception as fallback_error:
                                    if logs:
                                        logs.error(f'Не удалось отправить даже очищенный текст: {fallback_error}')
                                    raise text_error
                        else:
                            if logs:
                                logs.info(f'Нет контента для пользователя {user_id}')
                    except Exception as e:
                        if logs:
                            logs.exception(f'Не удалось отправить сообщение {user_id}: {e}')
                        error_count += 1
                    await asyncio.sleep(0.25)

            tasks = [send_to_user(uid) for uid in users]
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
                if logs:
                    logs.info(f'Рассылка завершена: успешно {success_count}, ошибок {error_count}')
        except Exception as e:
            if logs:
                logs.exception(f'Общая ошибка рассылки: {e}')
        finally:
            # Always close the bot session after use
            try:
                await bot.session.close()
                if logs:
                    logs.info('Сессия бота закрыта')
            except Exception as e:
                if logs:
                    logs.warning(f'Ошибка при закрытии сессии: {e}')
    except Exception as e:
        if logs:
            logs.exception(f'Ошибка импорта или инициализации бота: {e}')
        else:
            print(f'Ошибка импорта или инициализации бота: {e}')

@app.route('/test')
def test():
    return render_template('test.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    # If user is already authenticated, redirect to index
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Check credentials
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            user = User(username)
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Неверное имя пользователя или пароль')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        title = request.form.get('title', '')
        description = request.form.get('description', '')
        
        # Детальное логирование входящих данных
        if logs:
            logs.info(f'Полученные данные формы:')
            logs.info(f'  Заголовок: {repr(title)}')
            logs.info(f'  Описание: {repr(description)}')
            logs.info(f'  Длина описания: {len(description)} символов')
        else:
            print(f'Полученные данные: заголовок="{title}", описание={len(description)} символов')
        
        # Проверяем наличие HTML-тегов в описании
        if '<' in description and '>' in description:
            if logs:
                logs.info('Обнаружены HTML-теги в описании')
                # Найдём все теги
                import re
                tags = re.findall(r'<[^>]+>', description)
                logs.info(f'Найденные теги: {tags}')
            else:
                print('Обнаружены HTML-теги в описании')
        
        # Проверяем переносы строк
        if '\n' in description:
            lines = description.split('\n')
            if logs:
                logs.info(f'Найдено {len(lines)} строк:')
                for i, line in enumerate(lines):
                    logs.info(f'  Строка {i+1}: {repr(line)}')
            else:
                print(f'Найдено {len(lines)} строк в описании')
        else:
            if logs:
                logs.warning('Нет переносов строк в описании!')
            else:
                print('Нет переносов строк в описании!')
        
        # Получаем количество файлов и обрабатываем их в правильном порядке
        media_count = int(request.form.get('images_count', 0))  # оставляем старое имя для совместимости
        media_paths = []
        
        # Обрабатываем файлы в порядке их индексов
        for i in range(media_count):
            file_key = f'image_{i:03d}'  # image_000, image_001, и т.д.
            if file_key in request.files:
                file = request.files[file_key]
                if file and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    # Определяем тип медиа для логирования
                    media_type = get_media_type(filename)
                    # Добавляем индекс к имени файла для сохранения порядка
                    name, ext = os.path.splitext(filename)
                    filename = f"{i:03d}_{name}{ext}"
                    save_path = UPLOAD_FOLDER / filename
                    file.save(save_path)
                    media_paths.append(str(save_path))
                    if logs:
                        logs.info(f'Сохранен {media_type}-файл {filename} на позиции {i}')
                    else:
                        print(f'Сохранен {media_type}-файл {filename}')
        
        # Запуск рассылки: используем новый подход без конфликтов
        def _run_broadcast():
            try:
                # Подсчитываем типы файлов для логов
                media_types = [get_media_type(p) for p in media_paths]
                type_counts = {}
                for mt in media_types:
                    type_counts[mt] = type_counts.get(mt, 0) + 1
                    
                print(f'Начинаем рассылку: заголовок="{title}", описание={len(description)} символов')
                print(f'Медиа-файлов: {len(media_paths)} ({type_counts})')
                print(f'Порядок файлов: {[os.path.basename(p) for p in media_paths]}')
                # Создаем новый цикл событий для этой задачи
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(broadcast_message(title, description, media_paths))
                loop.close()
                print('Рассылка успешно завершена')
            except Exception as e:
                print(f'Ошибка рассылки: {e}')
                if logs:
                    logs.exception('Подробная ошибка рассылки:')

        threading.Thread(target=_run_broadcast, daemon=True).start()
        
        # Return JSON response for AJAX requests
        if request.headers.get('Content-Type') == 'application/json' or request.is_json:
            return jsonify({
                'status': 'success',
                'message': 'Рассылка отправлена!'
            })
        
        flash('Рассылка отправлена!')
        return redirect(url_for('index'))
    
    return render_template('index.html')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

if __name__ == '__main__':
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    # Для продакшена Timeweb:
    import os
    
    host = os.getenv('HOST', '127.0.0.1')
    port = int(os.getenv('PORT', 8000))
    debug = os.getenv('DEBUG', 'False').lower() == 'true'
    
    app.run(host=host, port=port, debug=debug)