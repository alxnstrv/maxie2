from flask import Flask, render_template, request, jsonify
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'test-key'

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        title = request.form.get('title', '')
        description = request.form.get('description', '')
        
        # Логируем полученные данные для проверки работы редактора
        logger.info(f'Получен заголовок: {repr(title)}')
        logger.info(f'Получено описание: {repr(description)}')
        logger.info(f'Длина описания: {len(description)} символов')
        
        # Проверяем переносы строк
        if '\n' in description:
            lines = description.split('\n')
            logger.info(f'Найдено {len(lines)} строк:')
            for i, line in enumerate(lines, 1):
                logger.info(f'  Строка {i}: {repr(line)}')
        else:
            logger.warning('Переносы строк не найдены в описании!')
        
        # Проверяем HTML теги
        if '<' in description and '>' in description:
            import re
            tags = re.findall(r'<[^>]+>', description)
            logger.info(f'Найдены HTML теги: {tags}')
        
        return jsonify({
            'status': 'success',
            'message': 'Данные успешно получены!',
            'title': title,
            'description_preview': description[:100] + ('...' if len(description) > 100 else ''),
            'line_count': len(description.split('\n')),
            'char_count': len(description)
        })
    
    return render_template('index.html')

if __name__ == '__main__':
    print("Запуск админ-панели на http://localhost:5002")
    print("Все исправления текстового редактора применены:")
    print("- Enter создает новый абзац (двойной перенос)")
    print("- Shift+Enter создает одинарный перенос строки")
    print("- Поддержка всех форматов Telegram")
    print("- Исправлена обработка переносов строк")
    app.run(debug=True, port=5002, host='0.0.0.0')