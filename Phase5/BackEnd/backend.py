# backend.py
# Back End of the Digital Games Distribution System: the overnight batch processor.
#
# Intention: apply the day's transactions to yesterday's master files and write the new master files for tomorrow.
# Input files, in order: old users, old games, old collection, merged daily transaction file.
# Output files, in order: new users, new games, new collection.
# A failed constraint is printed as an ERROR line and skipped. A bad input stops the run and writes nothing.
#
# How to run (from the BackEnd folder, Python 3):
#   python3 backend.py users.txt games.txt collection.txt merged.atf new_users.txt new_games.txt new_collection.txt

import sys

from batch_processor import BatchProcessor
from error_log import FatalInputError
from file_manager import FileManager

FILE_ARGUMENT_COUNT = 7
USAGE = ("Usage: python3 backend.py <old users> <old games> <old collection> "
         "<merged transactions> <new users> <new games> <new collection>")


# Checks the command line, runs the batch and returns the exit code.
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
        print(f"ERROR: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
