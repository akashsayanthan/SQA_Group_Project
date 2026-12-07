# Unit tests for master_records.py: the in-memory records during a batch run.
from game import Game
from master_records import MasterRecords
from owned_game import OwnedGame
from user import User


# Builds records with two users, one game for sale and one ownership record.
def make_records():
    users = [User("admin", "AA", 0), User("fulluser", "FS", 5000)]
    games = [Game("Hades", "fulluser", 1500)]
    collection = [OwnedGame("Hades", "admin")]
    return MasterRecords(users, games, collection)


class TestConstructor:

    # Loads users, games and collection so each can be read back.
    def test_loads_all_three_lists(self):
        records = make_records()
        assert len(records.all_users()) == 2
        assert len(records.all_games()) == 1
        assert len(records.all_collection()) == 1


class TestFindUser:

    # Returns the account with the given username.
    def test_finds_existing_user(self):
        assert make_records().find_user("fulluser").credit == 5000

    # Returns None when no account has that username.
    def test_missing_user_is_none(self):
        assert make_records().find_user("nobody") is None


class TestAllUsers:

    # Returns the accounts in the order they were loaded.
    def test_keeps_creation_order(self):
        names = [user.name for user in make_records().all_users()]
        assert names == ["admin", "fulluser"]

    # Changing the returned list does not change the records.
    def test_returns_a_copy(self):
        records = make_records()
        records.all_users().clear()
        assert len(records.all_users()) == 2


class TestAddUser:

    # A new account is added at the end of the user list.
    def test_new_user_is_appended(self):
        records = make_records()
        records.add_user(User("newuser", "BS", 0))
        assert [user.name for user in records.all_users()][-1] == "newuser"


class TestAllGames:

    # Returns the games in the order they were listed.
    def test_returns_games(self):
        assert [game.name for game in make_records().all_games()] == ["Hades"]

    # Changing the returned list does not change the records.
    def test_returns_a_copy(self):
        records = make_records()
        records.all_games().clear()
        assert len(records.all_games()) == 1


class TestAddGame:

    # A new game is added to the end of the games for sale.
    def test_game_is_appended(self):
        records = make_records()
        records.add_game(Game("Celeste", "admin", 900))
        assert [game.name for game in records.all_games()] == ["Hades", "Celeste"]


class TestAllCollection:

    # Returns the ownership records.
    def test_returns_collection(self):
        collection = make_records().all_collection()
        assert (collection[0].game_name, collection[0].username) == ("Hades", "admin")

    # Changing the returned list does not change the records.
    def test_returns_a_copy(self):
        records = make_records()
        records.all_collection().clear()
        assert len(records.all_collection()) == 1
