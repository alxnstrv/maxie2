import os
from pathlib import Path

BOT_TOKEN = os.getenv('BOT_TOKEN', '7379196125:AAFD7J-KtaXMeBAe7Tzwske85fC-4oOT7hY')
DB_PATH = Path(__file__).parent / 'users.db'
