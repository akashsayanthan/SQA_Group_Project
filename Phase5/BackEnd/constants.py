# constants.py
# Fixed values used by the Back End: the end marker, field widths and transaction codes.

END_MARKER = "END"  # last line of every master file

# Field widths
USERNAME_WIDTH = 15
USER_TYPE_WIDTH = 2
CREDIT_WIDTH = 9
GAME_NAME_WIDTH = 26
PRICE_WIDTH = 6
TRANSACTION_CODE_WIDTH = 2

# Daily transaction codes
CODE_END_OF_SESSION = "00"
CODE_CREATE = "01"
CODE_DELETE = "02"
CODE_SELL = "03"
CODE_BUY = "04"
CODE_REFUND = "05"
CODE_ADD_CREDIT = "06"
