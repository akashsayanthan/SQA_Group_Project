# game.py
#
# Game
# One entry in the available games file: a game offered for sale, the username
# of the seller and the price in cents.

class Game:

    # Creates a game offered for sale by the given seller at the given price in cents.
    def __init__(self, name, seller, price):
        self.name = name
        self.seller = seller
        self.price = price
