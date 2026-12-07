# Unit tests for the delete (02), buy (04) and refund (05) transactions, and the
# master-record and user methods they use.
import pytest

from error_log import ErrorLog
from game import Game
from master_records import MasterRecords
from owned_game import OwnedGame
from transaction import BuyTransaction, DeleteTransaction, RefundTransaction
from user import User


# Builds records with an admin, a buyer and a seller, one game for sale and one ownership record.
def make_records():
    users = [User("admin", "AA", 0), User("buyer", "FS", 5000), User("seller", "SS", 1000)]
    games = [Game("Hades", "seller", 1500)]
    collection = [OwnedGame("Hades", "admin")]
    return MasterRecords(users, games, collection)


# Builds a delete line: code, 15-character username, type and money field.
def delete_line(username):
    return f"02 {username:<15} SS 000000.00"


# Builds a buy line: code, 26-character game, 15-character seller, 15-character buyer, 6-character price.
def buy_line(game, seller, buyer, price):
    return f"04 {game:<26} {seller:<15} {buyer:<15} {price}"


# Builds a refund line: code, 15-character buyer, 15-character seller, 9-character amount.
def refund_line(buyer, seller, amount):
    return f"05 {buyer:<15} {seller:<15} {amount}"


class TestDeleteTransaction:

    # Reads the username from the line.
    def test_from_line_reads_username(self):
        assert DeleteTransaction.from_line(delete_line("seller")).username == "seller"

    # Deleting an account removes it from the users.
    def test_removes_existing_account(self):
        records = make_records()
        DeleteTransaction.from_line(delete_line("seller")).apply(records, ErrorLog())
        assert records.find_user("seller") is None

    # Deleting an account also removes the games that account has for sale.
    def test_removes_games_for_sale(self):
        records = make_records()
        DeleteTransaction.from_line(delete_line("seller")).apply(records, ErrorLog())
        assert records.all_games() == []

    # Deleting an account that does not exist changes nothing and reports no error.
    def test_missing_account_is_ignored(self):
        records = make_records()
        log = ErrorLog()
        DeleteTransaction.from_line(delete_line("nobody")).apply(records, log)
        assert len(records.all_users()) == 3
        assert log.error_count == 0


class TestBuyTransaction:

    # Reads the game, seller, buyer and price from the line.
    def test_from_line_reads_fields(self):
        transaction = BuyTransaction.from_line(buy_line("Hades", "seller", "buyer", "015.00"))
        assert (transaction.game_name, transaction.seller_name, transaction.buyer_name, transaction.price) == \
            ("Hades", "seller", "buyer", 1500)

    # A purchase moves the price from the buyer to the seller.
    def test_moves_price_between_accounts(self):
        records = make_records()
        BuyTransaction.from_line(buy_line("Hades", "seller", "buyer", "015.00")).apply(records, ErrorLog())
        assert records.find_user("buyer").credit == 3500
        assert records.find_user("seller").credit == 2500

    # A purchase adds the game to the buyer's collection.
    def test_adds_game_to_buyer_collection(self):
        records = make_records()
        BuyTransaction.from_line(buy_line("Hades", "seller", "buyer", "015.00")).apply(records, ErrorLog())
        owned = [(o.game_name, o.username) for o in records.all_collection()]
        assert ("Hades", "buyer") in owned

    # A purchase that would leave the buyer with a negative balance is rejected.
    def test_insufficient_balance_is_rejected(self, capsys):
        records = make_records()
        log = ErrorLog()
        BuyTransaction.from_line(buy_line("Hades", "seller", "buyer", "99.00")).apply(records, log)
        assert log.error_count == 1
        assert records.find_user("buyer").credit == 5000
        assert "buyer balance would become negative" in capsys.readouterr().out

    # A purchase with a missing seller is reported and changes nothing.
    def test_missing_party_is_reported(self, capsys):
        records = make_records()
        log = ErrorLog()
        BuyTransaction.from_line(buy_line("Hades", "nobody", "buyer", "015.00")).apply(records, log)
        assert log.error_count == 1
        assert "buyer or seller does not exist" in capsys.readouterr().out
        assert records.find_user("buyer").credit == 5000
        assert len(records.all_collection()) == 1

    # The constructor stores the fields it is given.
    def test_constructor_stores_fields(self):
        transaction = BuyTransaction("raw", "Hades", "seller", "buyer", 1500)
        assert (transaction.game_name, transaction.price) == ("Hades", 1500)


class TestRefundTransaction:

    # Reads the buyer, seller and amount from the line.
    def test_from_line_reads_fields(self):
        transaction = RefundTransaction.from_line(refund_line("buyer", "seller", "000001.00"))
        assert (transaction.buyer_name, transaction.seller_name, transaction.amount) == ("buyer", "seller", 100)

    # A refund moves the amount from the seller back to the buyer.
    def test_moves_amount_back_to_buyer(self):
        records = make_records()
        RefundTransaction.from_line(refund_line("buyer", "seller", "000010.00")).apply(records, ErrorLog())
        assert records.find_user("buyer").credit == 6000
        assert records.find_user("seller").credit == 0

    # A refund that would leave the seller with a negative balance is rejected.
    def test_insufficient_seller_balance_is_rejected(self, capsys):
        records = make_records()
        log = ErrorLog()
        RefundTransaction.from_line(refund_line("buyer", "seller", "000020.00")).apply(records, log)
        assert log.error_count == 1
        assert records.find_user("seller").credit == 1000
        assert "seller balance would become negative" in capsys.readouterr().out

    # A refund with a missing buyer is reported and changes nothing.
    def test_missing_party_is_reported(self, capsys):
        records = make_records()
        log = ErrorLog()
        RefundTransaction.from_line(refund_line("nobody", "seller", "000001.00")).apply(records, log)
        assert log.error_count == 1
        assert "buyer or seller does not exist" in capsys.readouterr().out
        assert records.find_user("seller").credit == 1000

    # The constructor stores the fields it is given.
    def test_constructor_stores_fields(self):
        transaction = RefundTransaction("raw", "buyer", "seller", 100)
        assert (transaction.buyer_name, transaction.seller_name, transaction.amount) == ("buyer", "seller", 100)


class TestMasterRecordsAndUserMethods:

    # Removing a user deletes the account and its games for sale, but keeps the ownership records.
    def test_remove_user_keeps_collection(self):
        records = make_records()
        records.remove_user("seller")
        assert records.find_user("seller") is None
        assert records.all_games() == []
        assert len(records.all_collection()) == 1

    # Adding to the collection appends a record for that user.
    def test_add_to_collection_appends_record(self):
        records = make_records()
        records.add_to_collection("buyer", "Hades")
        last = records.all_collection()[-1]
        assert (last.game_name, last.username) == ("Hades", "buyer")

    # Removing credit takes the amount off the balance.
    def test_remove_credit_subtracts(self):
        user = User("buyer", "FS", 5000)
        user.remove_credit(1250)
        assert user.credit == 3750
