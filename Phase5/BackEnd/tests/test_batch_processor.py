# Unit tests for batch_processor.py: running the whole batch on small sets of files.
import pytest

from batch_processor import BatchProcessor
from error_log import FatalInputError
from file_manager import FileManager
from transaction import AddCreditTransaction, CreateTransaction


# Writes a file in the folder and returns its path as a string.
def write(folder, name, text):
    path = folder / name
    path.write_text(text)
    return str(path)


# Creates a FileManager over small input files, with the given daily transactions.
def make_manager(folder, transactions):
    users = write(folder, "users.txt",
                  "admin           AA 000000.00\n"
                  "fulluser        FS 000050.00\n"
                  + "END".ljust(28) + "\n")
    games = write(folder, "games.txt", "END".ljust(49) + "\n")
    collection = write(folder, "collection.txt", "END".ljust(42) + "\n")
    day = write(folder, "day.atf", transactions)
    return FileManager(users, games, collection, day,
                       str(folder / "out_users.txt"), str(folder / "out_games.txt"),
                       str(folder / "out_collection.txt"))


class TestConstructor:

    # Stores the file manager it was given.
    def test_stores_file_manager(self, tmp_path):
        manager = make_manager(tmp_path, "")
        assert BatchProcessor(manager).file_manager is manager


class TestRun:

    # Applies every line, writes the new files, prints a summary and returns the failure count.
    def test_full_run_writes_files_and_counts_failures(self, tmp_path, capsys):
        transactions = (
            f"01 {'newuser':<15} {'FS':<2} 000000.00\n"   # creates newuser
            f"06 {'newuser':<15} {'FS':<2} 000005.00\n"   # adds 5.00 to newuser
            f"01 {'admin':<15} {'FS':<2} 000000.00\n"   # duplicate name: one constraint failure
            "00                    000000.00\n"
        )
        manager = make_manager(tmp_path, transactions)
        failures = BatchProcessor(manager).run()

        assert failures == 1
        assert "Processed 4 transaction lines with 1 constraint failure(s)." in capsys.readouterr().out
        written = (tmp_path / "out_users.txt").read_text().splitlines()
        assert written[2] == f"{'newuser':<15} {'FS':<2} 000005.00"
        assert written[-1].startswith("END")

    # A run with no failures reports zero.
    def test_clean_run_returns_zero(self, tmp_path):
        manager = make_manager(tmp_path, "00                    000000.00\n")
        assert BatchProcessor(manager).run() == 0

    # A bad line stops the run and no new files are written.
    def test_bad_line_stops_run_and_writes_nothing(self, tmp_path):
        manager = make_manager(tmp_path, "99 bad line\n")
        with pytest.raises(FatalInputError, match="unknown transaction code '99'"):
            BatchProcessor(manager).run()
        assert not (tmp_path / "out_users.txt").exists()


class TestParseLine:

    # A valid line becomes the matching transaction.
    def test_valid_line_returns_transaction(self, tmp_path):
        processor = BatchProcessor(make_manager(tmp_path, ""))
        assert isinstance(processor._parse_line(f"01 {'newuser':<15} {'FS':<2} 000000.00"), CreateTransaction)
        assert isinstance(processor._parse_line(f"06 {'newuser':<15} {'FS':<2} 000001.00"), AddCreditTransaction)

    # A bad line is reported with the name of the transaction file that held it.
    def test_bad_line_names_transaction_file(self, tmp_path):
        manager = make_manager(tmp_path, "")
        processor = BatchProcessor(manager)
        with pytest.raises(FatalInputError, match="day.atf"):
            processor._parse_line("99 nope")
