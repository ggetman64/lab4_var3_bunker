# Лабораторная работа №2 + №3 + №4 + №5 +№6
Квест "Подземный бункер". Вариант 3.
(Внесены изменения)
bunker
В describe, move и room_at заменил ифы на словари (descriptions, transitions, grid). Поиск через .get.
Сделал сет active = set() для систем. Добавил turn_on и check_systems.
Создал списки rooms и systems. 4 генератора списков: uppercase_systems, filtered_rooms, all_rooms_with_marker, room_descriptions_upper.

main
Удалил флаги power_on и code_entered. Теперь состояние проверяется через сет bunker.active функциями is_power_on, is_code_entered, is_door_open.
В инвентаре больше нет склейки строк, теперь собираю список items и делаю join.
Добавил команды systems и rooms.

pytest_bunker
Написал 7 тестов через assert. Проверяют сеты, словари, генераторы и логику (test_turn_on, test_check_systems, test_describe, test_filtered_rooms, test_move и др).
