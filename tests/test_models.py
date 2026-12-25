import pytest

from models import Item, Room, PoweredRoom, Player


def make_player(power_on=False):
    player = Player()
    player.power_on = power_on
    return player


class TestItem:
    def test_create_and_str(self):
        item = Item("батарейка")
        assert item.name == "батарейка"
        assert "батарейка" in str(item)

    def test_equality(self):
        assert Item("a") == Item("a")
        assert Item("a") != Item("b")


class TestRoom:
    def test_create(self):
        room = Room("storage", "Склад", 0, 0)
        assert room.name == "storage"
        assert room.items == []

    def test_add_remove_item(self):
        room = Room("storage", "Склад", 0, 0)
        item = Item("батарейка")
        room.add_item(item)
        assert room.items == [item]
        removed = room.remove_item("батарейка")
        assert removed is item
        assert room.items == []

    def test_str(self):
        room = Room("storage", "Склад", 0, 0)
        assert "storage" in str(room)


class TestPoweredRoom:
    def test_create(self):
        room = PoweredRoom("exit", "Дверь", 2, 1)
        assert isinstance(room, Room)
        assert room.needs_power is True

    def test_enter_without_power_raises(self):
        room = PoweredRoom("exit", "Дверь", 2, 1)
        player = make_player(power_on=False)
        with pytest.raises(PermissionError):
            room.enter(player)

    def test_enter_with_power(self):
        room = PoweredRoom("exit", "Дверь", 2, 1)
        player = make_player(power_on=True)
        msg = room.enter(player)
        assert "exit" in msg


@pytest.mark.parametrize(
    "room_cls, power_on, expect_error",
    [
        (Room, False, False),
        (Room, True, False),
        (PoweredRoom, False, True),
        (PoweredRoom, True, False),
    ],
)
def test_enter_polymorphism(room_cls, power_on, expect_error):
    room = room_cls("test", "Тестовая комната", 0, 0)
    player = Player()
    player.power_on = power_on

    if expect_error:
        with pytest.raises(PermissionError):
            room.enter(player)
    else:
        msg = room.enter(player)
        assert "test" in msg


class TestPlayer:
    def test_initial_state(self):
        player = Player()
        assert player.room_name == "airlock"
        assert player.flashlight_charge == 100
        assert player.inventory == []

    def test_take_and_use(self):
        player = Player()
        item = Item("батарейка")
        player.take(item)
        assert player.inventory == [item]
        used = player.use("батарейка")
        assert used is item
        assert player.inventory == []
        assert player.use("батарейка") is None

    def test_spend_charge(self):
        player = Player()
        player.spend_charge(30)
        assert player.flashlight_charge == 70

    def test_spend_charge_not_enough_raises(self):
        player = Player()
        with pytest.raises(ValueError):
            player.spend_charge(150)
        assert player.flashlight_charge == 100

    def test_spend_charge_negative_amount_raises(self):
        player = Player()
        with pytest.raises(ValueError):
            player.spend_charge(-10)

    def test_add_charge_capped(self):
        player = Player()
        player.set_flashlight_charge(50)
        player.add_charge(80)
        assert player.flashlight_charge == 100

    def test_encapsulation_set_charge_validates(self):
        player = Player()
        with pytest.raises(ValueError):
            player.set_flashlight_charge(-5)
        assert player.flashlight_charge == 100

    def test_str(self):
        player = Player()
        assert "Player" in str(player)
        assert "airlock" in str(player)