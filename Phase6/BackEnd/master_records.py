# master_records.py
#
# MasterRecords
# The in-memory copy of the three master files while the day's transactions are
# applied. Users are kept in a dictionary by username, and dictionaries keep
# insertion order, so the file order is preserved with new accounts last.
# Only this class and the transactions change these records.

from owned_game import OwnedGame


class MasterRecords:

    # Creates the records from the users, games and collection read from the old master files.
    def __init__(self, users, games, collection):
        self.users = {user.name: user for user in users}
        self.games = list(games)
        self.collection = list(collection)

    # Returns the user with the given username, or None if there is none.
    def find_user(self, username):
        return self.users.get(username)

    # Returns every user, in order of creation.
    def all_users(self):
        return list(self.users.values())

    # Returns every game offered for sale, in order of listing.
    def all_games(self):
        return list(self.games)

    # Returns every ownership record, in order of purchase.
    def all_collection(self):
        return list(self.collection)

    # Adds a new account. The caller has already checked that the name is free.
    def add_user(self, user):
        self.users[user.name] = user

    # Removes an account and every game that account has for sale.
    # Ownership records are kept, matching the Front End's behaviour.
    def remove_user(self, username):
        del self.users[username]
        self.games = [game for game in self.games if game.seller != username]

    # Adds a game to the list of games offered for sale.
    def add_game(self, game):
        self.games.append(game)

    # Records that the given user now owns a copy of the given game.
    def add_to_collection(self, username, game_name):
        self.collection.append(OwnedGame(game_name, username))
