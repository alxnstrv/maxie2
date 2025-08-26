from flask import Flask, render_template, request, redirect, url_for, flash
import os
from werkzeug.utils import secure_filename
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent / 'bot'))
from bot import broadcast_message
import asyncio
import threading

UPLOAD_FOLDER = Path(__file__).parent / 'static' / 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        title = request.form.get('title', '')
        description = request.form.get('description', '')
        files = request.files.getlist('images')
        image_paths = []
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                save_path = UPLOAD_FOLDER / filename
                file.save(save_path)
                image_paths.append(str(save_path))
        # Запуск рассылки
        threading.Thread(target=lambda: asyncio.run(broadcast_message(title, description, image_paths))).start()
        flash('Рассылка отправлена!')
        return redirect(url_for('index'))
    return render_template('index.html')

if __name__ == '__main__':
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    app.run(debug=True, port=5001)
