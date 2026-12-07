# owned_game.py
#
# OwnedGame
# One line of the game collection file: the username of a user who owns a copy
# of a game, and the name of that game.

class OwnedGame:

    # Creates a record saying that the given user owns a copy of the given game.
    def __init__(self, game_name, username):
        self.game_name = game_name
        self.username = username
