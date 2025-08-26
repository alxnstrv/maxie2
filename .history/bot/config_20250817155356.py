import os
from pathlib import Path

BOT_TOKEN = os.getenv('BOT_TOKEN', 'PASTE_YOUR_BOT_TOKEN_HERE')
DB_PATH = Path(__file__).parent / 'users.db'
