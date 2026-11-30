# user.py
# One account: its username, its type code and its credit balance in cents.


# An account in the current user accounts file.
class User:

    # Creates an account with the given username, type code and balance in cents.
    def __init__(self, name, user_type, credit):
        self.name = name
        self.user_type = user_type
        self.credit = credit

    # Adds an amount in cents to the balance.
    def add_credit(self, amount):
        self.credit += amount

    # Takes an amount in cents from the balance. Not active yet (used by buy and refund).
    # def remove_credit(self, amount):
    #     self.credit -= amount
