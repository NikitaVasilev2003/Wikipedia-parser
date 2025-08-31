#!/usr/bin/env bash
set -euo pipefail

echo "Настройка проекта Wikipedia Parser API"
echo "=========================================="

# Check if Poetry is installed
if ! command -v poetry &> /dev/null; then
    echo "Poetry не установлен. Устанавливаем..."
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
    echo "Poetry установлен"
else
    echo "Poetry уже установлен"
fi

# Check Python version and set Poetry environment
echo "Проверяем версию Python..."
if command -v python3.12 &> /dev/null; then
    echo "Python 3.12 найден, настраиваем Poetry environment..."
    poetry env use python3.12
else
    echo "Python 3.12 не найден, используем доступную версию"
    poetry env use python3
fi

# Install dependencies
echo "Устанавливаем зависимости..."
poetry install

# Setup environment file
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "Создаем .env файл из .env.example..."
        cp .env.example .env
    else
        echo ".env.example не найден, создайте .env файл вручную"
    fi
else
    echo ".env файл уже существует"
fi

echo ""
echo "Настройка завершена!"
echo "=========================================="
echo "Для активации виртуального окружения используйте:"
echo "source \$(poetry env info --path)/bin/activate"
echo ""
echo "Или для запуска команд без активации:"
echo "poetry run <команда>"
echo ""
echo "Примеры:"
echo "poetry run uvicorn app.main:app --reload"
echo "poetry run pytest"
