# master_records.py
# The users, games for sale and collection held in memory while the batch runs.

# from owned_game import OwnedGame


# Holds the three master files' records and gives access to them.
class MasterRecords:

    # Loads the users, games and collection read from the old files.
    def __init__(self, users, games, collection):
        self.users = {user.name: user for user in users}
        self.games = list(games)
        self.collection = list(collection)

    # Returns the user with this username, or None.
    def find_user(self, username):
        return self.users.get(username)

    # Returns every user, in creation order.
    def all_users(self):
        return list(self.users.values())

    # Returns every game for sale, in listing order.
    def all_games(self):
        return list(self.games)

    # Returns every ownership record.
    def all_collection(self):
        return list(self.collection)

    # Adds a new account. The caller checks that the name is free.
    def add_user(self, user):
        self.users[user.name] = user

    # Adds a game to the games for sale.
    def add_game(self, game):
        self.games.append(game)

    # Removes an account and its games for sale. Not active yet.
    # def remove_user(self, username):
    #     del self.users[username]
    #     self.games = [game for game in self.games if game.seller != username]

    # Records that a user owns a game. Not active yet.
    # def add_to_collection(self, username, game_name):
    #     self.collection.append(OwnedGame(game_name, username))
