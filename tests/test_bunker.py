import pytest
import bunker


# 1. Базовый генератор списков
def test_uppercase_systems():
    assert bunker.uppercase_systems() == ["LIGHT", "GENERATOR", "DOOR", "VENTILATION"]


# 2. Генератор с простым условием
def test_filtered_rooms():
    result = bunker.filtered_rooms()
    assert bunker.COMMAND not in result
    assert bunker.EXIT not in result


# 3. Генератор с полным условием (if-else), длина как у rooms
def test_all_rooms_with_marker():
    result = bunker.all_rooms_with_marker()
    assert len(result) == len(bunker.rooms)
    assert "ВХОД" in result


# 4. Генератор другой длины
def test_room_descriptions_upper():
    result = bunker.room_descriptions_upper()
    assert len(result) == len(bunker.descriptions)
    assert all(s == s.upper() for s in result)


# 5. Параметризованный тест (2 проверки внутри одной функции)
@pytest.mark.parametrize("code,expected", [
    ("1234", True),
    ("0000", False),
])
def test_check_code(code, expected):
    assert bunker.check_code(code) is expected