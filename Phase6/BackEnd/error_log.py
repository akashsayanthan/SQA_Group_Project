# error_log.py
#
# ErrorLog
# Prints each failed business constraint on the terminal as "ERROR: <message>"
# and counts them for the end-of-run summary.
#
# FatalInputError
# Raised when an input line or file can't be understood. The Back End stops at
# once, because bad input means its output files can't be trusted.

class FatalInputError(Exception):
    # Carries a description of the bad input, which main prints.
    pass


class ErrorLog:

    # Starts a log with no errors recorded.
    def __init__(self):
        self.error_count = 0

    # Prints one constraint failure and counts it.
    def record(self, message):
        self.error_count += 1
        print(f"ERROR: {message}")
