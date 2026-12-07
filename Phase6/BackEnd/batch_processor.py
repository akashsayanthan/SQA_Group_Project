# batch_processor.py
#
# BatchProcessor
# Runs the overnight batch. It reads the old master files, applies every daily
# transaction in file order to them, and writes the new master files. A
# transaction that breaks a business constraint is reported through the ErrorLog
# and skipped. A line that can't be understood stops the run before any new file is written.

from error_log import ErrorLog, FatalInputError
from master_records import MasterRecords
from transaction import TransactionParser


class BatchProcessor:

    # Creates a processor that reads and writes files through the given FileManager.
    def __init__(self, file_manager):
        self.file_manager = file_manager

    # Runs the whole batch and prints a summary. Returns the number of constraint failures.
    def run(self):
        records = MasterRecords(
            self.file_manager.read_users(),
            self.file_manager.read_games(),
            self.file_manager.read_collection(),
        )
        error_log = ErrorLog()
        transaction_lines = self.file_manager.read_transaction_lines()
        for line in transaction_lines:
            transaction = self._parse_line(line)
            transaction.apply(records, error_log)

        self.file_manager.write_users(records.all_users())
        self.file_manager.write_games(records.all_games())
        self.file_manager.write_collection(records.all_collection())
        print(f"Processed {len(transaction_lines)} transaction lines with "
              f"{error_log.error_count} constraint failure(s).")
        return error_log.error_count

    # Turns one line into a Transaction. A bad line is reported with the transaction file name.
    def _parse_line(self, line):
        try:
            return TransactionParser.parse(line)
        except FatalInputError as error:
            raise FatalInputError(f"{self.file_manager.transaction_file}: {error}")
