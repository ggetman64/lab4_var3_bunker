"""Игровая логика бункера: Bunker, главный цикл, сохранение/загрузка."""

import random

from models import Item, Room, PoweredRoom, Player
from storage import SaveManager


class Bunker:
    SECRET_CODE = "1234"
    SAVE_PATH = "bunker_save.json"
    MOVE_COST = 10

    def __init__(self, save_path=None):
        self.player = Player()
        self.save_manager = SaveManager(save_path or self.SAVE_PATH)
        self._rooms = self._build_rooms()
        self._map = {
            "airlock": ["living", "exit"],
            "living": ["airlock", "storage", "generator"],
            "storage": ["living"],
            "generator": ["living", "command"],
            "command": ["generator"],
            "exit": ["airlock"],
        }
        self._place_items()

    # ---------- Построение мира ----------
    def _build_rooms(self):
        return {
            "airlock": Room("airlock", "Шлюз. Вход в бункер.", 2, 0),
            "living": Room("living", "Жилой блок. Пахнет пылью.", 1, 0),
            "storage": Room("storage", "Склад с припасами.", 0, 0),
            "generator": Room("generator", "Генераторная. Тут есть рубильник.", 1, 1),
            "command": Room("command", "Командный пункт.", 1, 2),
            "exit": PoweredRoom("exit", "Гермодверь на поверхность.", 2, 1),
        }

    def _place_items(self):
        self._rooms["storage"].add_item(Item("батарейка", "battery"))
        self._rooms["storage"].add_item(Item("батарейка", "battery"))
        self._rooms["generator"].add_item(Item("рубильник", "switch"))
        self._rooms["command"].add_item(Item("записка", "note"))

    # ---------- Свойства ----------
    @property
    def current_room(self):
        return self._rooms[self.player.room_name]

    @property
    def rooms(self):
        return dict(self._rooms)

    # ---------- Генераторы списков ----------
    def items_in_current_room(self):
        """Предметы в текущей комнате (генератор списка)."""
        return [item.name for item in self.current_room.items]

    def problem_zones(self):
        """«Проблемные зоны»: комнаты с питанием, которое сейчас выключено."""
        return [
            room.name
            for room in self._rooms.values()
            if isinstance(room, PoweredRoom)
            and room.needs_power
            and not self.player.power_on
        ]

    def rooms_with_uncollected_items(self):
        """Комнаты, где ещё лежат неподобранные предметы."""
        return [room.name for room in self._rooms.values() if room.items]

    # ---------- Отрисовка ----------
    def draw_map(self):
        width = 12
        border = "+" + ("-" * width + "+") * 3
        lines = [border]
        for row in range(3):
            line = "|"
            for col in range(3):
                found = None
                for room in self._rooms.values():
                    if room.x == col and room.y == row:
                        found = room
                        break
                if found is None:
                    inner = " " * width
                elif found.name == self.player.room_name:
                    inner = f"[{found.name}]".center(width)
                else:
                    inner = found.name.center(width)
                line += inner + "|"
            lines.append(line)
            lines.append(border)
        return "\n".join(lines)

    def show_screen(self, message=""):
        print("\n" * 2)
        print("=" * 60)
        print(self.draw_map())
        print("=" * 60)

        room = self.current_room
        print(f"Вы в комнате: {room.name.upper()} ({room.desc})")

        items = self.items_in_current_room()
        if items:
            print("Предметы здесь: " + ", ".join(items))

        if isinstance(room, PoweredRoom):
            opened = self.player.power_on and self.player.code_entered
            print(f"Статус гермодвери: {'ОТКРЫТА' if opened else 'ЗАКРЫТА'}")

        print("-" * 60)
        inv = ", ".join(item.name for item in self.player.inventory) or "пусто"
        power_str = "ВКЛ" if self.player.power_on else "выкл"
        print(
            f"Питание: {power_str} | Фонарик: {self.player.flashlight_charge}% "
            f"| Инвентарь: {inv}"
        )
        print("-" * 60)

        if message:
            print(message)
            print("=" * 60)

        print(
            "Команды: help | look | go <комната> | take <предмет> | "
            "use <предмет> | code <число> | zones | rooms | save | load | exit"
        )
        print("=" * 60)

    # ---------- Действия ----------
    def move(self, room_name):
        allowed = self._map.get(self.player.room_name, [])
        if room_name not in allowed:
            return "Нельзя туда пройти."

        target = self._rooms.get(room_name)
        if target is None:
            return "Такой комнаты нет."

        # Полиморфный вход: Room всегда пускает, PoweredRoom требует питание.
        try:
            target.enter(self.player)
        except PermissionError as exc:
            return str(exc)

        if room_name == "exit":
            if not self.player.code_entered:
                return "Дверь заперта: введите код."
            return "WIN"

        if self.player.flashlight_charge < self.MOVE_COST:
            return "Фонарик разряжен! Используйте батарейку."

        self.player.spend_charge(self.MOVE_COST)
        self.player.room_name = room_name

        msg = (
            f"Вы перешли в комнату: {room_name}. "
            f"(Заряд: {self.player.flashlight_charge}%)"
        )

        if random.random() < 0.2 and self.player.flashlight_charge >= self.MOVE_COST:
            self.player.spend_charge(self.MOVE_COST)
            msg += "\nСвет мигнул! Фонарик теряет заряд."

        return msg

    def take(self, item_name):
        item = self.current_room.remove_item(item_name)
        if item is None:
            return "Здесь нет такого предмета."
        self.player.take(item)
        return f"Вы взяли: {item_name}."

    def use(self, item_name):
        if item_name == "батарейка":
            if self.player.use("батарейка") is not None:
                self.player.add_charge(30)
                return (
                    f"Батарейка использована. "
                    f"Заряд: {self.player.flashlight_charge}%"
                )
            item = self.current_room.remove_item("батарейка")
            if item is not None:
                self.player.add_charge(30)
                return (
                    "Вы подобрали и использовали батарейку. "
                    f"Заряд: {self.player.flashlight_charge}%"
                )
            return "У вас нет батарейки."

        if item_name == "рубильник":
            if self.player.room_name == "generator":
                self.player.power_on = True
                return "Вы дёрнули рубильник. Питание включено!"
            return "Рубильник находится в генераторной."

        if item_name == "записка":
            if (
                self.player.room_name == "command"
                or any(i.name == "записка" for i in self.player.inventory)
            ):
                return f"В записке написано: КОД = {self.SECRET_CODE}"
            return "У вас нет записки."

        return "Нельзя использовать этот предмет."

    def enter_code(self, code):
        if not code.isdigit():
            return "Ошибка: код должен состоять только из цифр!"
        if code == self.SECRET_CODE:
            self.player.code_entered = True
            return "Код верный! Дверь разблокирована. Идите на exit."
        return "Неверный код."

    def look(self):
        room = self.current_room
        return f"Вы осмотрелись. {room.desc}"

    def help_text(self):
        return (
            "Доступные команды:\n"
            "  help           - эта справка\n"
            "  look           - осмотреться\n"
            "  go <комната>   - перейти в комнату\n"
            "  take <предмет> - взять предмет\n"
            "  use <предмет>  - использовать предмет\n"
            "  code <число>   - ввести код\n"
            "  zones          - проблемные зоны\n"
            "  rooms          - комнаты с предметами\n"
            "  save           - сохранить игру (JSON)\n"
            "  load           - загрузить игру (JSON)\n"
            "  exit           - выйти из игры"
        )

    # ---------- Состояние и сохранение ----------
    def get_state(self):
        return {
            "room": self.player.room_name,
            "flashlight_charge": self.player.flashlight_charge,
            "power_on": self.player.power_on,
            "code_entered": self.player.code_entered,
            "inventory": [item.name for item in self.player.inventory],
            "rooms_items": {
                name: [item.name for item in room.items]
                for name, room in self._rooms.items()
            },
        }

    def set_state(self, state):
        room_name = state.get("room", "airlock")
        if room_name not in self._rooms:
            room_name = "airlock"
        self.player.room_name = room_name

        self.player.set_flashlight_charge(int(state.get("flashlight_charge", 100)))
        self.player.power_on = bool(state.get("power_on", False))
        self.player.code_entered = bool(state.get("code_entered", False))

        self.player.clear_inventory()
        for name in state.get("inventory", []):
            self.player.take(Item(name))

        rooms_items = state.get("rooms_items", {})
        for name, room in self._rooms.items():
            room.clear_items()
            for item_name in rooms_items.get(name, []):
                room.add_item(Item(item_name))

    def _check_game_over(self):
        if self.player.flashlight_charge >= self.MOVE_COST:
            return False
        if any(item.name == "батарейка" for item in self.player.inventory):
            return False
        if any(item.name == "батарейка" for item in self.current_room.items):
            return False
        if self.player.room_name == "exit":
            return False
        return True

    # ---------- Главный цикл ----------
    def run(self):
        self.show_screen("ЦЕЛЬ: Включите питание, узнайте код и выйдите из бункера.")

        while True:
            cmd = input("> ").strip().lower()
            if not cmd:
                continue

            verb, _, arg = cmd.partition(" ")
            arg = arg.strip()
            msg = ""

            if verb == "help":
                msg = self.help_text()
            elif verb == "look":
                msg = self.look()
            elif verb == "go":
                msg = self.move(arg)
                if msg == "WIN":
                    self.show_screen(
                        "*** ПОБЕДА! Вы открыли гермодверь и вышли из бункера! ***"
                    )
                    break
            elif verb == "take":
                msg = self.take(arg)
            elif verb == "use":
                msg = self.use(arg)
            elif verb == "code":
                msg = self.enter_code(arg)
            elif verb == "zones":
                zones = self.problem_zones()
                msg = "Проблемные зоны: " + (", ".join(zones) if zones else "нет")
            elif verb == "rooms":
                rooms = self.rooms_with_uncollected_items()
                msg = "Комнаты с предметами: " + (
                    ", ".join(rooms) if rooms else "нет"
                )
            elif verb == "save":
                try:
                    self.save_manager.save(self.get_state())
                    msg = f"Игра сохранена в {self.save_manager.path}."
                except OSError as exc:
                    msg = f"Ошибка сохранения: {exc}"
            elif verb == "load":
                try:
                    self.set_state(self.save_manager.load())
                    msg = f"Игра загружена из {self.save_manager.path}."
                except (FileNotFoundError, ValueError, OSError) as exc:
                    msg = f"Ошибка загрузки: {exc}"
            elif verb == "exit":
                print("Вы вышли из игры. До встречи!")
                break
            else:
                msg = "Некорректная команда. Введите help."

            self.show_screen(msg)

            if self._check_game_over():
                self.show_screen(
                    "Фонарик окончательно сел. Вы остались в темноте... ИГРА ПРОИГРАНА."
                )
                break