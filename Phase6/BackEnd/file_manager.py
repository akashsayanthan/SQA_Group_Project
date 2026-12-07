# file_manager.py
#
# FileManager
# The only class that touches files. It reads the three old master files and
# the merged daily transaction file, and writes the three new master files.
#
# Master files are fixed-width and end with a line whose first field is END;
# reading stops at that line. Lines may end in Unix (LF) or Windows (CRLF)
# line endings, since the Front End is often run on Windows.
#
# The Back End assumes correct input, so a missing input file is a fatal error.

from constants import (
    CREDIT_WIDTH, END_MARKER, GAME_NAME_WIDTH, PRICE_WIDTH, USER_TYPE_WIDTH, USERNAME_WIDTH,
)
from error_log import FatalInputError
from fixed_width import join_fields, split_fields
from formatter import Formatter
from game import Game
from owned_game import OwnedGame
from user import User

# Field widths of each master file, in the order the fields appear on a line.
USER_WIDTHS = [USERNAME_WIDTH, USER_TYPE_WIDTH, CREDIT_WIDTH]
GAME_WIDTHS = [GAME_NAME_WIDTH, USERNAME_WIDTH, PRICE_WIDTH]
COLLECTION_WIDTHS = [GAME_NAME_WIDTH, USERNAME_WIDTH]


class FileManager:

    # Remembers the seven file names given on the command line.
    def __init__(self, old_users_file, old_games_file, old_collection_file, transaction_file,
                 new_users_file, new_games_file, new_collection_file):
        self.old_users_file = old_users_file
        self.old_games_file = old_games_file
        self.old_collection_file = old_collection_file
        self.transaction_file = transaction_file
        self.new_users_file = new_users_file
        self.new_games_file = new_games_file
        self.new_collection_file = new_collection_file

    # Reads every account from the old current user accounts file, up to END.
    def read_users(self):
        rows = self._read_fields_until_end(self.old_users_file, USER_WIDTHS)
        return [User(name, user_type, Formatter.parse_money(credit)) for name, user_type, credit in rows]

    # Reads every game offered for sale from the old available games file, up to END.
    def read_games(self):
        rows = self._read_fields_until_end(self.old_games_file, GAME_WIDTHS)
        return [Game(name, seller, Formatter.parse_money(price)) for name, seller, price in rows]

    # Reads every ownership record from the old game collection file, up to END.
    def read_collection(self):
        rows = self._read_fields_until_end(self.old_collection_file, COLLECTION_WIDTHS)
        return [OwnedGame(game_name, username) for game_name, username in rows]

    # Returns every non-blank line of the merged daily transaction file, unchanged.
    def read_transaction_lines(self):
        return [line for line in self._read_lines(self.transaction_file) if line.strip()]

    # Writes the accounts to the new current user accounts file, followed by the END line.
    def write_users(self, users):
        lines = [join_fields([user.name, user.user_type, Formatter.format_money(user.credit, CREDIT_WIDTH)],
                             USER_WIDTHS)
                 for user in users]
        lines.append(join_fields([END_MARKER, "", ""], USER_WIDTHS))
        self._write_lines(self.new_users_file, lines)

    # Writes the games to the new available games file, followed by the END line.
    def write_games(self, games):
        lines = [join_fields([game.name, game.seller, Formatter.format_money(game.price, PRICE_WIDTH)],
                             GAME_WIDTHS)
                 for game in games]
        lines.append(join_fields([END_MARKER, "", ""], GAME_WIDTHS))
        self._write_lines(self.new_games_file, lines)

    # Writes the ownership records to the new game collection file, followed by the END line.
    def write_collection(self, collection):
        lines = [join_fields([owned.game_name, owned.username], COLLECTION_WIDTHS) for owned in collection]
        lines.append(join_fields([END_MARKER, ""], COLLECTION_WIDTHS))
        self._write_lines(self.new_collection_file, lines)

    # Returns the split fields of each line of a master file, stopping at the END line.
    def _read_fields_until_end(self, file_name, widths):
        rows = []
        for line in self._read_lines(file_name):
            fields = split_fields(line, widths)
            if fields[0] == END_MARKER:
                break
            rows.append(fields)
        return rows

    # Returns every line of a file with its line ending removed. Stops the program if the file can't be opened.
    def _read_lines(self, file_name):
        try:
            with open(file_name) as file:
                return [line.rstrip("\r\n") for line in file]
        except OSError:
            raise FatalInputError(f"cannot open input file {file_name}")

    # Writes each line to a file, one per line, replacing any earlier contents.
    def _write_lines(self, file_name, lines):
        with open(file_name, "w") as file:
            for line in lines:
                file.write(line + "\n")
