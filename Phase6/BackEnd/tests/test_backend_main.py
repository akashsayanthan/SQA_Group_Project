# Unit tests for backend.py: the command line checks and the exit code of main.
import pytest

import backend


# Writes the seven input and output file names into a folder, with one transaction file.
def make_args(folder, transactions="00                    000000.00\n"):
    users = folder / "users.txt"
    users.write_text("END".ljust(28) + "\n")
    games = folder / "games.txt"
    games.write_text("END".ljust(49) + "\n")
    collection = folder / "collection.txt"
    collection.write_text("END".ljust(42) + "\n")
    day = folder / "day.atf"
    day.write_text(transactions)
    return [
        "backend.py", str(users), str(games), str(collection), str(day),
        str(folder / "new_users.txt"), str(folder / "new_games.txt"), str(folder / "new_collection.txt"),
    ]


class TestMain:

    # The wrong number of file names prints the usage and returns 1.
    def test_wrong_argument_count_returns_one(self, capsys):
        assert backend.main(["backend.py", "only_one"]) == 1
        assert "Usage: python3 backend.py" in capsys.readouterr().err

    # A complete run returns 0 and writes the three new files.
    def test_successful_run_returns_zero(self, tmp_path):
        argv = make_args(tmp_path)
        assert backend.main(argv) == 0
        assert (tmp_path / "new_users.txt").exists()
        assert (tmp_path / "new_games.txt").exists()
        assert (tmp_path / "new_collection.txt").exists()

    # A missing input file returns 1 and prints the fatal error.
    def test_missing_input_returns_one(self, tmp_path, capsys):
        argv = make_args(tmp_path)
        argv[1] = str(tmp_path / "does_not_exist.txt")
        assert backend.main(argv) == 1
        assert "ERROR: fatal error, cannot open input file" in capsys.readouterr().out

    # Running backend.py as a script with no file names prints the usage and exits with code 1.
    def test_script_entry_point_without_arguments(self, monkeypatch, capsys):
        import runpy
        import sys
        monkeypatch.setattr(sys, "argv", ["backend.py"])
        with pytest.raises(SystemExit) as exit_info:
            runpy.run_path("backend.py", run_name="__main__")
        assert exit_info.value.code == 1
        assert "Usage: python3 backend.py" in capsys.readouterr().err
