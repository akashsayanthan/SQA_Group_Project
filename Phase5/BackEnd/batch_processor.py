# batch_processor.py
# Runs the batch: loads the old files, applies each daily transaction in order, then writes the new files.


from error_log import ErrorLog, FatalInputError
from master_records import MasterRecords
from transaction import TransactionParser


# Controls one run of the batch.
class BatchProcessor:

    # Stores the FileManager used for all file access.
    def __init__(self, file_manager):
        self.file_manager = file_manager

    # Applies every transaction, writes the new files and prints a summary.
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

    # Parses one line. A bad line is reported with the transaction file name.
    def _parse_line(self, line):
        try:
            return TransactionParser.parse(line)
        except FatalInputError as error:
            raise FatalInputError(f"{self.file_manager.transaction_file}: {error}")
