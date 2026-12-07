# Unit tests for transaction.py: reading each daily transaction line and applying it to the records.
import pytest

from error_log import ErrorLog, FatalInputError
from game import Game
from master_records import MasterRecords
from transaction import (
    AccountTransaction, AddCreditTransaction, BuyTransaction, CreateTransaction,
    DeleteTransaction, EndOfSessionTransaction, RefundTransaction, SellTransaction,
    Transaction, TransactionParser,
)
from user import User


# Builds a line with a 2-character code, a 15-character name, a 2-character type and a money field.
def account_line(code, name, user_type, money):
    return f"{code} {name:<15} {user_type:<2} {money}"


# Builds a sell line: code, 26-character game name, 15-character seller, 6-character price.
def sell_line(game, seller, price):
    return f"03 {game:<26} {seller:<15} {price}"


# Builds records with an admin account and a full standard account holding 50.00.
def make_records():
    return MasterRecords([User("admin", "AA", 0), User("fulluser", "FS", 5000)], [], [])


class TestBaseTransaction:

    # Creating a transaction from a line keeps that line.
    def test_from_line_keeps_raw_line(self):
        assert Transaction.from_line("anything").raw_line == "anything"

    # The base class does not know how to apply itself.
    def test_apply_is_not_implemented(self):
        with pytest.raises(NotImplementedError):
            Transaction("line").apply(make_records(), ErrorLog())

    # A rejected transaction prints the rule and the line, and counts one error.
    def test_reject_reports_rule_and_line(self, capsys):
        log = ErrorLog()
        Transaction("01 bad").reject(log, "some rule")
        assert capsys.readouterr().out == "ERROR: constraint violated (some rule): 01 bad\n"
        assert log.error_count == 1


class TestEndOfSessionTransaction:

    # Applying the end of session changes nothing and reports no error.
    def test_apply_changes_nothing(self):
        records = make_records()
        log = ErrorLog()
        EndOfSessionTransaction.from_line("00                    000000.00").apply(records, log)
        assert len(records.all_users()) == 2
        assert log.error_count == 0


class TestAccountTransaction:

    # Reads the username, user type and amount from an account line.
    def test_from_line_reads_fields(self):
        transaction = AccountTransaction.from_line(account_line("06", "fulluser", "FS", "000020.00"))
        assert (transaction.username, transaction.user_type, transaction.amount) == ("fulluser", "FS", 2000)

    # Stores the fields it is given directly.
    def test_constructor_stores_fields(self):
        transaction = AccountTransaction("raw", "admin", "AA", 7)
        assert (transaction.username, transaction.user_type, transaction.amount) == ("admin", "AA", 7)


class TestCreateTransaction:

    # A new name creates an account with zero credit and the given type.
    def test_creates_new_account_with_zero_credit(self):
        records = make_records()
        log = ErrorLog()
        CreateTransaction.from_line(account_line("01", "newuser", "BS", "000000.00")).apply(records, log)
        created = records.find_user("newuser")
        assert (created.user_type, created.credit) == ("BS", 0)
        assert log.error_count == 0

    # A name that already exists is rejected, and the existing account is left alone.
    def test_duplicate_name_is_rejected(self, capsys):
        records = make_records()
        log = ErrorLog()
        CreateTransaction.from_line(account_line("01", "admin", "FS", "000000.00")).apply(records, log)
        assert log.error_count == 1
        assert records.find_user("admin").user_type == "AA"
        assert "new user name already exists" in capsys.readouterr().out


class TestAddCreditTransaction:

    # Adds the amount to the balance of an existing account.
    def test_adds_to_existing_account(self):
        records = make_records()
        AddCreditTransaction.from_line(account_line("06", "fulluser", "FS", "000020.00")).apply(records, ErrorLog())
        assert records.find_user("fulluser").credit == 7000

    # An account that does not exist is reported as a constraint failure and nothing changes.
    def test_missing_account_is_reported(self, capsys):
        records = make_records()
        log = ErrorLog()
        AddCreditTransaction.from_line(account_line("06", "nobody", "FS", "000020.00")).apply(records, log)
        assert log.error_count == 1
        assert "account does not exist" in capsys.readouterr().out
        assert records.find_user("fulluser").credit == 5000


class TestSellTransaction:

    # Reads the game name, seller and price from a sell line.
    def test_from_line_reads_fields(self):
        transaction = SellTransaction.from_line(sell_line("Hades", "fulluser", "015.00"))
        assert (transaction.game_name, transaction.seller_name, transaction.price) == ("Hades", "fulluser", 1500)

    # Stores the fields it is given directly.
    def test_constructor_stores_fields(self):
        transaction = SellTransaction("raw", "Hades", "fulluser", 1500)
        assert (transaction.game_name, transaction.seller_name, transaction.price) == ("Hades", "fulluser", 1500)

    # Applying a sell adds the game to the games for sale.
    def test_apply_lists_game(self):
        records = make_records()
        SellTransaction.from_line(sell_line("Celeste", "admin", "009.00")).apply(records, ErrorLog())
        game = records.all_games()[-1]
        assert (game.name, game.seller, game.price) == ("Celeste", "admin", 900)


class TestTransactionParser:

    # Each active code gives the matching class.
    @pytest.mark.parametrize("line, expected_class", [
        ("00                    000000.00", EndOfSessionTransaction),
        (account_line("01", "x", "FS", "000000.00"), CreateTransaction),
        (sell_line("G", "x", "001.00"), SellTransaction),
        (account_line("06", "x", "FS", "000001.00"), AddCreditTransaction),
        (account_line("02", "x", "FS", "000000.00"), DeleteTransaction),
        ("04 " + "G".ljust(26) + " " + "x".ljust(15) + " " + "y".ljust(15) + " 001.00", BuyTransaction),
        ("05 " + "x".ljust(15) + " " + "y".ljust(15) + " 000001.00", RefundTransaction),
    ])
    def test_active_codes_map_to_classes(self, line, expected_class):
        assert isinstance(TransactionParser.parse(line), expected_class)

    # Unknown codes are refused.
    @pytest.mark.parametrize("code", ["07", "zz"])
    def test_inactive_or_unknown_codes_are_refused(self, code):
        with pytest.raises(FatalInputError, match=f"unknown transaction code '{code}'"):
            TransactionParser.parse(f"{code} something")
