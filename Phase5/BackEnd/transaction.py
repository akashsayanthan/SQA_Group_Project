# transaction.py
# One class per daily transaction line. Each reads its own line and applies its change to the master records.
# Active now: end of session (00), create (01), sell (03), add credit (06).
# Commented out for now: delete (02), buy (04), refund (05).

from constants import (
    CODE_ADD_CREDIT, CODE_CREATE, CODE_END_OF_SESSION, CODE_SELL,
    CREDIT_WIDTH, GAME_NAME_WIDTH, PRICE_WIDTH, TRANSACTION_CODE_WIDTH,
    USER_TYPE_WIDTH, USERNAME_WIDTH,
)
from error_log import FatalInputError
from fixed_width import split_fields
from formatter import Formatter
from game import Game
from user import User


# Returns the fields of a line, skipping its two-character code and the space after it.
def read_fields(raw_line, widths):
    return split_fields(raw_line[TRANSACTION_CODE_WIDTH + 1:], widths)


# Base class for one daily transaction line.
class Transaction:

    # Keeps the original line so error messages can quote it.
    def __init__(self, raw_line):
        self.raw_line = raw_line

    # Builds a transaction from its line.
    @classmethod
    def from_line(cls, raw_line):
        return cls(raw_line)

    # Applies this transaction to the master records. Subclasses override this.
    def apply(self, records, error_log):
        raise NotImplementedError

    # Reports a broken constraint, naming the rule and the line that broke it.
    def reject(self, error_log, rule):
        error_log.record(f"constraint violated ({rule}): {self.raw_line}")


# Code 00: the end of one Front End session. Changes nothing.
class EndOfSessionTransaction(Transaction):

    # Does nothing.
    def apply(self, records, error_log):
        pass


# Base for codes 01 and 06: a username, a user type and an amount.
class AccountTransaction(Transaction):

    # Stores the username, user type and amount with the line.
    def __init__(self, raw_line, username, user_type, amount):
        super().__init__(raw_line)
        self.username = username
        self.user_type = user_type
        self.amount = amount

    # Reads the username, user type and amount from the line.
    @classmethod
    def from_line(cls, raw_line):
        username, user_type, amount_text = read_fields(
            raw_line, [USERNAME_WIDTH, USER_TYPE_WIDTH, CREDIT_WIDTH])
        return cls(raw_line, username, user_type, Formatter.parse_money(amount_text))


# Code 01: creates a new account with zero credit.
class CreateTransaction(AccountTransaction):

    # Adds the account, unless the name already exists.
    def apply(self, records, error_log):
        if records.find_user(self.username) is not None:
            self.reject(error_log, "new user name already exists")
            return
        records.add_user(User(self.username, self.user_type, 0))


# Code 06: adds credit to an existing account.
class AddCreditTransaction(AccountTransaction):

    # Adds the amount to the account's balance, if the account exists.
    def apply(self, records, error_log):
        user = records.find_user(self.username)
        if user is not None:
            user.add_credit(self.amount)


# Code 03: lists a game for sale at a price.
class SellTransaction(Transaction):

    # Stores the game name, seller and price.
    def __init__(self, raw_line, game_name, seller_name, price):
        super().__init__(raw_line)
        self.game_name = game_name
        self.seller_name = seller_name
        self.price = price

    # Reads the game name, seller and price from the line.
    @classmethod
    def from_line(cls, raw_line):
        game_name, seller_name, price_text = read_fields(
            raw_line, [GAME_NAME_WIDTH, USERNAME_WIDTH, PRICE_WIDTH])
        return cls(raw_line, game_name, seller_name, Formatter.parse_money(price_text))

    # Adds the game to the games offered for sale.
    def apply(self, records, error_log):
        records.add_game(Game(self.game_name, self.seller_name, self.price))


# Code 02: removes an account and the games it has for sale. Not active yet.
# class DeleteTransaction(AccountTransaction):
#
#     # Removes the account if it exists.
#     def apply(self, records, error_log):
#         if records.find_user(self.username) is not None:
#             records.remove_user(self.username)


# Code 04: a purchase. Not active yet.
# class BuyTransaction(Transaction):
#
#     # Stores the game name, seller, buyer and price.
#     def __init__(self, raw_line, game_name, seller_name, buyer_name, price):
#         super().__init__(raw_line)
#         self.game_name = game_name
#         self.seller_name = seller_name
#         self.buyer_name = buyer_name
#         self.price = price
#
#     # Reads the game name, seller, buyer and price from the line.
#     @classmethod
#     def from_line(cls, raw_line):
#         game_name, seller_name, buyer_name, price_text = read_fields(
#             raw_line, [GAME_NAME_WIDTH, USERNAME_WIDTH, USERNAME_WIDTH, PRICE_WIDTH])
#         return cls(raw_line, game_name, seller_name, buyer_name, Formatter.parse_money(price_text))
#
#     # Moves the price from buyer to seller and adds the game to the buyer's collection.
#     def apply(self, records, error_log):
#         buyer = records.find_user(self.buyer_name)
#         seller = records.find_user(self.seller_name)
#         if buyer is None or seller is None:
#             return
#         if buyer.credit < self.price:
#             self.reject(error_log, "buyer balance would become negative")
#             return
#         buyer.remove_credit(self.price)
#         seller.add_credit(self.price)
#         records.add_to_collection(self.buyer_name, self.game_name)


# Code 05: moves credit from a seller back to a buyer. Not active yet.
# class RefundTransaction(Transaction):
#
#     # Stores the buyer, seller and amount.
#     def __init__(self, raw_line, buyer_name, seller_name, amount):
#         super().__init__(raw_line)
#         self.buyer_name = buyer_name
#         self.seller_name = seller_name
#         self.amount = amount
#
#     # Reads the buyer, seller and amount from the line.
#     @classmethod
#     def from_line(cls, raw_line):
#         buyer_name, seller_name, amount_text = read_fields(
#             raw_line, [USERNAME_WIDTH, USERNAME_WIDTH, CREDIT_WIDTH])
#         return cls(raw_line, buyer_name, seller_name, Formatter.parse_money(amount_text))
#
#     # Moves the amount from seller to buyer, unless the seller would go negative.
#     def apply(self, records, error_log):
#         buyer = records.find_user(self.buyer_name)
#         seller = records.find_user(self.seller_name)
#         if buyer is None or seller is None:
#             return
#         if seller.credit < self.amount:
#             self.reject(error_log, "seller balance would become negative")
#             return
#         seller.remove_credit(self.amount)
#         buyer.add_credit(self.amount)


# Chooses the Transaction class for each daily transaction line.
class TransactionParser:

    # Maps each active code to its class. Codes 02, 04 and 05 are commented out for now.
    TRANSACTION_CLASSES = {
        CODE_END_OF_SESSION: EndOfSessionTransaction,
        CODE_CREATE: CreateTransaction,
        CODE_SELL: SellTransaction,
        CODE_ADD_CREDIT: AddCreditTransaction,
        # CODE_DELETE: DeleteTransaction,
        # CODE_BUY: BuyTransaction,
        # CODE_REFUND: RefundTransaction,
    }

    # Returns the Transaction for one line. Raises FatalInputError for an unknown code.
    @classmethod
    def parse(cls, raw_line):
        code = raw_line[:TRANSACTION_CODE_WIDTH]
        transaction_class = cls.TRANSACTION_CLASSES.get(code)
        if transaction_class is None:
            raise FatalInputError(f"unknown transaction code '{code}' in line: {raw_line}")
        return transaction_class.from_line(raw_line)
