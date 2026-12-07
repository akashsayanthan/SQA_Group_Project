# user.py
#
# User
# One account from the current user accounts file: its username, its type code
# ("AA", "FS", "BS" or "SS") and its credit balance in cents. The balance only
# changes through add_credit and remove_credit.

class User:

    # Creates an account with the given username, type code and balance in cents.
    def __init__(self, name, user_type, credit):
        self.name = name
        self.user_type = user_type
        self.credit = credit

    # Adds an amount in cents to the balance.
    def add_credit(self, amount):
        self.credit += amount

    # Takes an amount in cents from the balance. The caller checks that the
    # balance stays non-negative before calling this.
    def remove_credit(self, amount):
        self.credit -= amount
