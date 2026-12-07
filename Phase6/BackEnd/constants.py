# constants.py
#
# Every fixed value the Back End uses, kept in one place: the end marker, the
# field widths of the master files and transaction lines, and the daily
# transaction codes. If the client changes a width or a code, this is the only
# file that needs to change.
#
# Money is held as whole cents (for example $15.50 is stored as 1550) so that
# additions and comparisons are exact. formatter.py converts to and from text.

END_MARKER = "END"  # name on the last line of every master file

# ---- Field widths ----
# Fields are left-justified and separated by one space, so each line's length
# follows from these widths.

USERNAME_WIDTH = 15         # left-justified, space-filled
USER_TYPE_WIDTH = 2         # "AA", "FS", "BS" or "SS"
CREDIT_WIDTH = 9            # zero-filled money, e.g. 001000.00
GAME_NAME_WIDTH = 26        # left-justified, space-filled
PRICE_WIDTH = 6             # zero-filled money, e.g. 015.00
TRANSACTION_CODE_WIDTH = 2  # "00" to "06", the first field of every daily transaction line

# ---- Daily transaction codes ----

CODE_END_OF_SESSION = "00"
CODE_CREATE = "01"
CODE_DELETE = "02"
CODE_SELL = "03"
CODE_BUY = "04"
CODE_REFUND = "05"
CODE_ADD_CREDIT = "06"
