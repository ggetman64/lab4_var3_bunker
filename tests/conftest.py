import sys
from pathlib import Path

# Добавляем корень проекта в sys.path, чтобы тесты видели models/storage/game
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))