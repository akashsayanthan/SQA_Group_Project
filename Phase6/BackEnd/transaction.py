# transaction.py
#
# Transaction
# The base class for one daily transaction line. Each subclass reads its own
# fixed-width layout (from_line) and changes the master records as its
# transaction requires (apply). A transaction that would break a business
# constraint is not applied. It is reported through the ErrorLog and skipped.
#
# Business constraints (from the project requirements):
#   - a newly created user must have a name different from every existing user
#   - no user may be left with a negative credit balance
#
# Subclasses: EndOfSessionTransaction (00), AccountTransaction and its three
# subclasses CreateTransaction (01), DeleteTransaction (02) and
# AddCreditTransaction (06), SellTransaction (03), BuyTransaction (04) and
# RefundTransaction (05).
#
# TransactionParser
# Turns one daily transaction line into the Transaction subclass matching the
# two-character code at the start of the line.

from constants import (
    CODE_ADD_CREDIT, CODE_BUY, CODE_CREATE, CODE_DELETE, CODE_END_OF_SESSION,
    CODE_REFUND, CODE_SELL, CREDIT_WIDTH, GAME_NAME_WIDTH, PRICE_WIDTH,
    TRANSACTION_CODE_WIDTH, USER_TYPE_WIDTH, USERNAME_WIDTH,
)
from error_log import FatalInputError
from fixed_width import split_fields
from formatter import Formatter
from game import Game
from user import User


# Returns the fields of a daily transaction line, skipping its code and the space after it.
def read_fields(raw_line, widths):
    return split_fields(raw_line[TRANSACTION_CODE_WIDTH + 1:], widths)


class Transaction:

    # Keeps the line the transaction came from, so ERROR messages can quote it.
    def __init__(self, raw_line):
        self.raw_line = raw_line

    # Builds a transaction from its line. Subclasses with fields override this.
    @classmethod
    def from_line(cls, raw_line):
        return cls(raw_line)

    # Changes the master records as this transaction requires. Subclasses override this.
    def apply(self, records, error_log):
        raise NotImplementedError

    # Reports a broken constraint, naming the rule and the transaction that broke it.
    def reject(self, error_log, rule):
        error_log.record(f"constraint violated ({rule}): {self.raw_line}")


class EndOfSessionTransaction(Transaction):

    # Code 00 marks the end of one Front End session. It changes nothing.
    def apply(self, records, error_log):
        pass


class AccountTransaction(Transaction):

    # Base for codes 01, 02 and 06, whose lines hold a username, a user type and an amount.
    # For create and delete the amount is the account's balance; for add credit it is the amount added.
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


class CreateTransaction(AccountTransaction):

    # Code 01: adds a new account with zero credit. The name must not already exist.
    def apply(self, records, error_log):
        if records.find_user(self.username) is not None:
            self.reject(error_log, "new user name already exists")
            return
        records.add_user(User(self.username, self.user_type, 0))


class DeleteTransaction(AccountTransaction):

    # Code 02: removes an account and the games it has for sale.
    # The Front End only writes deletes for accounts that exist, so a missing account is ignored.
    def apply(self, records, error_log):
        if records.find_user(self.username) is not None:
            records.remove_user(self.username)


class AddCreditTransaction(AccountTransaction):

    # Code 06: adds the amount on the line to an existing account's balance.
    def apply(self, records, error_log):
        user = records.find_user(self.username)
        if user is None:
            self.reject(error_log, "account does not exist")
            return
        user.add_credit(self.amount)


class RefundTransaction(Transaction):

    # Code 05: moves an amount of credit from the seller back to the buyer.
    def __init__(self, raw_line, buyer_name, seller_name, amount):
        super().__init__(raw_line)
        self.buyer_name = buyer_name
        self.seller_name = seller_name
        self.amount = amount

    # Reads the buyer, the seller and the amount from the line.
    @classmethod
    def from_line(cls, raw_line):
        buyer_name, seller_name, amount_text = read_fields(
            raw_line, [USERNAME_WIDTH, USERNAME_WIDTH, CREDIT_WIDTH])
        return cls(raw_line, buyer_name, seller_name, Formatter.parse_money(amount_text))

    # Moves the amount from seller to buyer, unless the seller would go negative.
    def apply(self, records, error_log):
        buyer = records.find_user(self.buyer_name)
        seller = records.find_user(self.seller_name)
        if buyer is None or seller is None:
            self.reject(error_log, "buyer or seller does not exist")
            return
        if seller.credit < self.amount:
            self.reject(error_log, "seller balance would become negative")
            return
        seller.remove_credit(self.amount)
        buyer.add_credit(self.amount)


class SellTransaction(Transaction):

    # Code 03: puts a game up for sale at the given price.
    def __init__(self, raw_line, game_name, seller_name, price):
        super().__init__(raw_line)
        self.game_name = game_name
        self.seller_name = seller_name
        self.price = price

    # Reads the game name, the seller and the price from the line.
    @classmethod
    def from_line(cls, raw_line):
        game_name, seller_name, price_text = read_fields(
            raw_line, [GAME_NAME_WIDTH, USERNAME_WIDTH, PRICE_WIDTH])
        return cls(raw_line, game_name, seller_name, Formatter.parse_money(price_text))

    # Adds the game to the games offered for sale.
    def apply(self, records, error_log):
        records.add_game(Game(self.game_name, self.seller_name, self.price))


class BuyTransaction(Transaction):

    # Code 04: a purchase. Credit moves from buyer to seller and the buyer owns the game afterwards.
    def __init__(self, raw_line, game_name, seller_name, buyer_name, price):
        super().__init__(raw_line)
        self.game_name = game_name
        self.seller_name = seller_name
        self.buyer_name = buyer_name
        self.price = price

    # Reads the game name, the seller, the buyer and the price from the line.
    @classmethod
    def from_line(cls, raw_line):
        game_name, seller_name, buyer_name, price_text = read_fields(
            raw_line, [GAME_NAME_WIDTH, USERNAME_WIDTH, USERNAME_WIDTH, PRICE_WIDTH])
        return cls(raw_line, game_name, seller_name, buyer_name, Formatter.parse_money(price_text))

    # Moves the price from buyer to seller and records the game in the buyer's collection,
    # unless the buyer would go negative.
    def apply(self, records, error_log):
        buyer = records.find_user(self.buyer_name)
        seller = records.find_user(self.seller_name)
        if buyer is None or seller is None:
            self.reject(error_log, "buyer or seller does not exist")
            return
        if buyer.credit < self.price:
            self.reject(error_log, "buyer balance would become negative")
            return
        buyer.remove_credit(self.price)
        seller.add_credit(self.price)
        records.add_to_collection(self.buyer_name, self.game_name)


class TransactionParser:

    # Maps each daily transaction code to the class that reads lines with that code.
    TRANSACTION_CLASSES = {
        CODE_END_OF_SESSION: EndOfSessionTransaction,
        CODE_CREATE: CreateTransaction,
        CODE_DELETE: DeleteTransaction,
        CODE_SELL: SellTransaction,
        CODE_BUY: BuyTransaction,
        CODE_REFUND: RefundTransaction,
        CODE_ADD_CREDIT: AddCreditTransaction,
    }

    # Returns the Transaction for one daily transaction line.
    # Raises FatalInputError if the code is unknown, because the file can't be trusted.
    @classmethod
    def parse(cls, raw_line):
        code = raw_line[:TRANSACTION_CODE_WIDTH]
        transaction_class = cls.TRANSACTION_CLASSES.get(code)
        if transaction_class is None:
            raise FatalInputError(f"unknown transaction code '{code}' in line: {raw_line}")
        return transaction_class.from_line(raw_line)
