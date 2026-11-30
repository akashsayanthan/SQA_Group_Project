# owned_game.py
# One line of the game collection file: a user who owns a copy of a game.


# A record that a user owns a copy of a game.
class OwnedGame:

    # Stores the game name and the owner's username.
    def __init__(self, game_name, username):
        self.game_name = game_name
        self.username = username
