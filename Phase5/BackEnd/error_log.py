# error_log.py
# Reporting: ErrorLog prints constraint failures, and FatalInputError stops the run.


# Raised when an input file or line can't be read, which stops the run.
class FatalInputError(Exception):
    pass


# Prints constraint failures as ERROR lines and counts them.
class ErrorLog:

    # Starts with no errors.
    def __init__(self):
        self.error_count = 0

    # Prints one ERROR line and counts it.
    def record(self, message):
        self.error_count += 1
        print(f"ERROR: {message}")
