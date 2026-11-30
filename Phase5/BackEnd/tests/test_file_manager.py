# Unit tests for file_manager.py: reading and writing the master files and the transaction file.
#
# Path coverage target: FileManager._read_fields_until_end (see TestReadFieldsUntilEndPaths).
import pytest

from error_log import FatalInputError
from file_manager import FileManager
from game import Game
from owned_game import OwnedGame
from user import User


# Builds a users line of 28 characters.
def users_line(name, user_type, money):
    return f"{name:<15} {user_type:<2} {money}"


# Builds a games line of 49 characters.
def games_line(name, seller, price):
    return f"{name:<26} {seller:<15} {price}"


# Builds a collection line of 42 characters.
def collection_line(game_name, username):
    return f"{game_name:<26} {username:<15}"


# Writes text to a file in the given folder and returns its path as a string.
def write_text(folder, name, text, newline=None):
    path = folder / name
    with open(path, "w", newline=newline) as file:
        file.write(text)
    return str(path)


# Creates a FileManager whose seven paths all point into the given folder.
def make_manager(folder, users=None, games=None, collection=None, transactions=None):
    users_path = write_text(folder, "users.txt", users or "END".ljust(28) + "\n")
    games_path = write_text(folder, "games.txt", games or "END".ljust(49) + "\n")
    collection_path = write_text(folder, "collection.txt", collection or "END".ljust(42) + "\n")
    transactions_path = write_text(folder, "day.atf", transactions or "")
    return FileManager(
        users_path, games_path, collection_path, transactions_path,
        str(folder / "new_users.txt"), str(folder / "new_games.txt"), str(folder / "new_collection.txt"),
    )


class TestReadUsers:

    # Reads each account with its balance in cents.
    def test_reads_accounts(self, tmp_path):
        text = users_line("admin", "AA", "000000.00") + "\n" + users_line("fulluser", "FS", "000020.00") + "\n"
        manager = make_manager(tmp_path, users=text + "END".ljust(28) + "\n")
        users = manager.read_users()
        assert [(u.name, u.user_type, u.credit) for u in users] == [("admin", "AA", 0), ("fulluser", "FS", 2000)]

    # Lines after the END line are not read.
    def test_stops_at_end_line(self, tmp_path):
        text = users_line("admin", "AA", "000000.00") + "\n" + "END".ljust(28) + "\n" + users_line("ghost", "FS", "000001.00") + "\n"
        manager = make_manager(tmp_path, users=text)
        assert [u.name for u in manager.read_users()] == ["admin"]

    # Windows line endings are read the same as Unix ones.
    def test_reads_windows_line_endings(self, tmp_path):
        text = users_line("admin", "AA", "000000.00") + "\r\n" + "END".ljust(28) + "\r\n"
        manager = make_manager(tmp_path)
        manager.old_users_file = write_text(tmp_path, "crlf.txt", text, newline="")
        assert [u.name for u in manager.read_users()] == ["admin"]

    # A missing input file stops the run with a fatal error that names the file.
    def test_missing_file_is_fatal(self, tmp_path):
        manager = make_manager(tmp_path)
        manager.old_users_file = str(tmp_path / "nope.txt")
        with pytest.raises(FatalInputError, match="cannot open input file"):
            manager.read_users()


class TestReadGamesAndCollection:

    # Reads each game for sale with its price in cents.
    def test_reads_games(self, tmp_path):
        text = games_line("Hades", "fulluser", "015.00") + "\n" + "END".ljust(49) + "\n"
        games = make_manager(tmp_path, games=text).read_games()
        assert [(g.name, g.seller, g.price) for g in games] == [("Hades", "fulluser", 1500)]

    # Reads each ownership record.
    def test_reads_collection(self, tmp_path):
        text = collection_line("Hades", "buyuser") + "\n" + "END".ljust(42) + "\n"
        owned = make_manager(tmp_path, collection=text).read_collection()
        assert [(o.game_name, o.username) for o in owned] == [("Hades", "buyuser")]


class TestReadTransactionLines:

    # Returns every non-blank line and skips blank ones.
    def test_skips_blank_lines(self, tmp_path):
        manager = make_manager(tmp_path, transactions="00   a\n\n   \n06 b\n")
        assert manager.read_transaction_lines() == ["00   a", "06 b"]


class TestWriteFiles:

    # The accounts file has one 28-character line per account, then the END line.
    def test_write_users_format(self, tmp_path):
        manager = make_manager(tmp_path)
        manager.write_users([User("admin", "AA", 100000)])
        lines = (tmp_path / "new_users.txt").read_text().splitlines()
        assert lines[0] == "admin           AA 001000.00"
        assert len(lines[0]) == 28
        assert lines[1].startswith("END") and len(lines[1]) == 28

    # The games file has one 49-character line per game, then the END line.
    def test_write_games_format(self, tmp_path):
        manager = make_manager(tmp_path)
        manager.write_games([Game("Hades", "fulluser", 1500)])
        lines = (tmp_path / "new_games.txt").read_text().splitlines()
        assert lines[0] == "Hades".ljust(26) + " " + "fulluser".ljust(15) + " " + "015.00"
        assert len(lines[0]) == 49
        assert lines[1].startswith("END") and len(lines[1]) == 49

    # The collection file has one 42-character line per record, then the END line.
    def test_write_collection_format(self, tmp_path):
        manager = make_manager(tmp_path)
        manager.write_collection([OwnedGame("Hades", "buyuser")])
        lines = (tmp_path / "new_collection.txt").read_text().splitlines()
        assert lines[0] == collection_line("Hades", "buyuser")
        assert len(lines[0]) == 42
        assert lines[1].startswith("END") and len(lines[1]) == 42

    # Written accounts can be read back unchanged.
    def test_users_round_trip(self, tmp_path):
        manager = make_manager(tmp_path)
        manager.write_users([User("admin", "AA", 100000), User("fulluser", "FS", 2050)])
        manager.old_users_file = str(tmp_path / "new_users.txt")
        assert [(u.name, u.credit) for u in manager.read_users()] == [("admin", 100000), ("fulluser", 2050)]


class TestReadLines:

    # Lines are returned without their Windows or Unix line endings.
    def test_strips_line_endings(self, tmp_path):
        path = write_text(tmp_path, "mixed.txt", "a\r\nb\n", newline="")
        manager = make_manager(tmp_path)
        assert manager._read_lines(path) == ["a", "b"]

    # An unreadable file stops the run with a fatal error.
    def test_missing_file_is_fatal(self, tmp_path):
        manager = make_manager(tmp_path)
        with pytest.raises(FatalInputError):
            manager._read_lines(str(tmp_path / "missing.txt"))


class TestWriteLines:

    # Each line is written on its own line, replacing any earlier contents.
    def test_replaces_file_contents(self, tmp_path):
        path = write_text(tmp_path, "out.txt", "old contents that are longer\n")
        manager = make_manager(tmp_path)
        manager._write_lines(path, ["one", "two"])
        assert (tmp_path / "out.txt").read_text() == "one\ntwo\n"


class TestReadFieldsUntilEndPaths:
    # The loop in _read_fields_until_end has four paths, and each is tested once:
    #   path 1: the file has no lines, so the loop never runs
    #   path 2: lines with no END line, so the loop runs to the end of the file
    #   path 3: rows, then END, so the loop breaks after some rows
    #   path 4: END on the first line, so the loop breaks with no rows

    WIDTHS = [15, 2, 9]

    # Path 1: an empty file gives no rows.
    def test_path_1_empty_file(self, tmp_path):
        manager = make_manager(tmp_path)
        path = write_text(tmp_path, "empty.txt", "")
        assert manager._read_fields_until_end(path, self.WIDTHS) == []

    # Path 2: rows with no END line are all returned.
    def test_path_2_no_end_line(self, tmp_path):
        manager = make_manager(tmp_path)
        path = write_text(tmp_path, "rows.txt", users_line("a", "AA", "000000.00") + "\n" + users_line("b", "FS", "000001.00") + "\n")
        assert manager._read_fields_until_end(path, self.WIDTHS) == [["a", "AA", "000000.00"], ["b", "FS", "000001.00"]]

    # Path 3: rows before END are returned and rows after END are ignored.
    def test_path_3_rows_then_end(self, tmp_path):
        manager = make_manager(tmp_path)
        path = write_text(tmp_path, "rows.txt", users_line("a", "AA", "000000.00") + "\n" + "END".ljust(28) + "\n" + users_line("late", "FS", "000001.00") + "\n")
        assert manager._read_fields_until_end(path, self.WIDTHS) == [["a", "AA", "000000.00"]]

    # Path 4: END on the first line gives no rows.
    def test_path_4_end_first(self, tmp_path):
        manager = make_manager(tmp_path)
        path = write_text(tmp_path, "rows.txt", "END".ljust(28) + "\n" + users_line("late", "FS", "000001.00") + "\n")
        assert manager._read_fields_until_end(path, self.WIDTHS) == []
