# Unit tests for the small classes: User, Game, OwnedGame, ErrorLog and FatalInputError.
import pytest

from error_log import ErrorLog, FatalInputError
from game import Game
from owned_game import OwnedGame
from user import User


class TestUser:

    # Stores the name, type and balance it was created with.
    def test_constructor_stores_fields(self):
        user = User("admin", "AA", 1500)
        assert (user.name, user.user_type, user.credit) == ("admin", "AA", 1500)

    # Adds an amount in cents to the balance.
    def test_add_credit(self):
        user = User("admin", "AA", 5)
        user.add_credit(3)
        assert user.credit == 8


class TestGame:

    # Stores the name, seller and price of the game.
    def test_constructor_stores_fields(self):
        game = Game("Hades", "fulluser", 1500)
        assert (game.name, game.seller, game.price) == ("Hades", "fulluser", 1500)


class TestOwnedGame:

    # Stores the game name and the owner's username.
    def test_constructor_stores_fields(self):
        owned = OwnedGame("Hades", "buyuser")
        assert (owned.game_name, owned.username) == ("Hades", "buyuser")


class TestErrorLog:

    # A new log has no errors.
    def test_starts_with_zero_errors(self):
        assert ErrorLog().error_count == 0

    # Recording a failure prints an ERROR line and increases the count.
    def test_record_prints_and_counts(self, capsys):
        log = ErrorLog()
        log.record("something broke")
        assert capsys.readouterr().out == "ERROR: something broke\n"
        assert log.error_count == 1


class TestFatalInputError:

    # The exception carries its message, so main can print it.
    def test_carries_message(self):
        with pytest.raises(FatalInputError, match="bad line"):
            raise FatalInputError("bad line")
