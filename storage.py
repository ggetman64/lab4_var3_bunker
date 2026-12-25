"""Сохранение и загрузка состояния игры в JSON."""

import json
import os


class SaveManager:
    """Класс-хранилище для JSON-файла сохранения."""

    def __init__(self, path="bunker_save.json"):
        self.path = str(path)

    def save(self, state):
        """Сохраняет словарь состояния в JSON."""
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load(self):
        """Загружает JSON-объект (словарь).

        Исключения:
            FileNotFoundError — файл не существует;
            ValueError — файл не является корректным JSON-объектом (словарём).
        """
        if not os.path.exists(self.path):
            raise FileNotFoundError(f"Файл сохранения не найден: {self.path}")
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Некорректный JSON в файле {self.path}: {exc}"
            ) from exc
        if not isinstance(data, dict):
            raise ValueError(
                f"Ожидался JSON-объект (словарь), получено: {type(data).__name__}"
            )
        return data