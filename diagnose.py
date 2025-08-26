#!/usr/bin/env python3
import subprocess
import sys
import time

print("=" * 50)
print("ДИАГНОСТИКА СИСТЕМЫ")
print("=" * 50)

# Проверяем Python
try:
    print(f"Python версия: {sys.version}")
    print("✅ Python работает")
except Exception as e:
    print(f"❌ Ошибка Python: {e}")

# Проверяем процессы
try:
    result = subprocess.run(['ps', 'aux'], capture_output=True, text=True, timeout=10)
    python_processes = [line for line in result.stdout.split('\n') if 'python' in line.lower()]
    print(f"\n📊 Найдено Python процессов: {len(python_processes)}")
    for proc in python_processes[:5]:  # показываем первые 5
        print(f"   {proc}")
except Exception as e:
    print(f"❌ Ошибка проверки процессов: {e}")

# Проверяем порты
try:
    result = subprocess.run(['lsof', '-i', ':5002'], capture_output=True, text=True, timeout=10)
    if result.stdout.strip():
        print(f"\n🔌 Порт 5002 занят:")
        print(result.stdout)
    else:
        print(f"\n🔌 Порт 5002 свободен")
except Exception as e:
    print(f"❌ Ошибка проверки портов: {e}")

# Проверяем Flask
try:
    import flask
    print(f"✅ Flask версия: {flask.__version__}")
except ImportError as e:
    print(f"❌ Flask не найден: {e}")

# Проверяем aiogram
try:
    import aiogram
    print(f"✅ aiogram версия: {aiogram.__version__}")
except ImportError as e:
    print(f"❌ aiogram не найден: {e}")

print("\n" + "=" * 50)
print("ДИАГНОСТИКА ЗАВЕРШЕНА")
print("=" * 50)