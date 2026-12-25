"""Модуль предметной области: Item, Room, PoweredRoom, Player."""


class Item:
    """Предмет в бункере."""

    def __init__(self, name, kind="misc"):
        self.name = name
        self.kind = kind

    def __str__(self):
        return f"Item({self.name})"

    def __repr__(self):
        return f"Item({self.name!r}, kind={self.kind!r})"

    def __eq__(self, other):
        return isinstance(other, Item) and self.name == other.name


class Room:
    """Комната бункера."""

    def __init__(self, name, desc, x, y):
        self.name = name
        self.desc = desc
        self.x = x
        self.y = y
        self._items = []

    @property
    def items(self):
        """Копия списка предметов (защита внутреннего состояния)."""
        return list(self._items)

    def add_item(self, item):
        if not isinstance(item, Item):
            raise TypeError("add_item ожидает объект Item")
        self._items.append(item)

    def remove_item(self, name):
        """Удаляет и возвращает предмет по имени или None."""
        for item in self._items:
            if item.name == name:
                self._items.remove(item)
                return item
        return None

    def clear_items(self):
        self._items.clear()

    def enter(self, player):
        """Полиморфный метод входа. Базовая комната всегда доступна."""
        return f"Вы вошли в комнату: {self.name}."

    def __str__(self):
        return f"Room({self.name})"

    def __repr__(self):
        return f"Room({self.name!r}, x={self.x}, y={self.y})"


class PoweredRoom(Room):
    """Комната, для входа в которую нужно питание."""

    def __init__(self, name, desc, x, y, needs_power=True):
        super().__init__(name, desc, x, y)
        self._needs_power = needs_power

    @property
    def needs_power(self):
        return self._needs_power

    def enter(self, player):
        """Переопределённый enter: без питания вход запрещён."""
        if self._needs_power and not player.power_on:
            raise PermissionError(
                f"Комната {self.name} обесточена: вход запрещён."
            )
        return f"Вы вошли в комнату: {self.name}."

    def __str__(self):
        return f"PoweredRoom({self.name})"


class Player:
    """Игрок: инвентарь, заряд фонарика, состояние питания/кода."""

    def __init__(self, room_name="airlock"):
        self.room_name = room_name
        self._inventory = []
        self._flashlight_charge = 100
        self.power_on = False
        self.code_entered = False

    @property
    def inventory(self):
        """Копия инвентаря."""
        return list(self._inventory)

    @property
    def flashlight_charge(self):
        return self._flashlight_charge

    def take(self, item):
        if not isinstance(item, Item):
            raise TypeError("take ожидает объект Item")
        self._inventory.append(item)

    def use(self, name):
        """Удаляет предмет по имени из инвентаря и возвращает его (или None)."""
        for item in self._inventory:
            if item.name == name:
                self._inventory.remove(item)
                return item
        return None

    def spend_charge(self, amount):
        """Списывает заряд. Не позволяет уйти в минус."""
        if amount < 0:
            raise ValueError("Количество заряда не может быть отрицательным")
        if amount > self._flashlight_charge:
            raise ValueError(
                f"Недостаточно заряда: нужно {amount}, есть {self._flashlight_charge}"
            )
        self._flashlight_charge -= amount
        return self._flashlight_charge

    def add_charge(self, amount):
        if amount < 0:
            raise ValueError("Количество заряда не может быть отрицательным")
        self._flashlight_charge = min(100, self._flashlight_charge + amount)
        return self._flashlight_charge

    def set_flashlight_charge(self, value):
        if not (0 <= value <= 100):
            raise ValueError("Заряд должен быть в диапазоне 0..100")
        self._flashlight_charge = value

    def clear_inventory(self):
        self._inventory.clear()

    def __str__(self):
        return (
            f"Player(room={self.room_name!r}, "
            f"charge={self._flashlight_charge}, "
            f"items={len(self._inventory)})"
        )

    def __repr__(self):
        return self.__str__()