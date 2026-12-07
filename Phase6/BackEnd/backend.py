# backend.py
#
# Back End for the Digital Games Distribution System (CSCI 3060U).
#
# This is the overnight batch processor. It reads yesterday's master files and
# the merged daily transaction file produced by the Front End, applies every
# transaction in order, and writes the new master files for tomorrow's Front End.
# Each failed business constraint is printed as an ERROR line and skipped. A
# malformed input is a fatal error: the program prints it and stops without
# writing the new files.
#
# Input files (command line order, all fixed-width text):
#   1. old current user accounts file
#   2. old available games file
#   3. old game collection file
#   4. merged daily transaction file (Front End daily files concatenated, one 00 line per session)
#
# Output files (written only if the run completes):
#   5. new current user accounts file
#   6. new available games file
#   7. new game collection file
#
# How to run (Python 3, standard library only, from the folder holding these .py files):
#   python3 backend.py users.txt games.txt collection.txt merged.atf new_users.txt new_games.txt new_collection.txt
#
# Program modules: constants, fixed_width, formatter, user, game, owned_game,
# error_log, master_records, transaction, file_manager, batch_processor.

import sys

from batch_processor import BatchProcessor
from error_log import FatalInputError
from file_manager import FileManager

# Number of file names expected after the program name.
FILE_ARGUMENT_COUNT = 7
USAGE = ("Usage: python3 backend.py <old users> <old games> <old collection> "
         "<merged transactions> <new users> <new games> <new collection>")


# Checks the command line, runs the batch and returns the exit code (0 for success).
def main(argv):
    if len(argv) != FILE_ARGUMENT_COUNT + 1:
        print(USAGE, file=sys.stderr)
        return 1

    old_users, old_games, old_collection, transactions, new_users, new_games, new_collection = argv[1:]
    file_manager = FileManager(old_users, old_games, old_collection, transactions,
                               new_users, new_games, new_collection)
    try:
        BatchProcessor(file_manager).run()
    except FatalInputError as error:
        print(f"ERROR: fatal error, {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
