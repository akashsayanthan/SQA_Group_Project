# game.py
# One game offered for sale: its name, seller and price in cents.


# A game listed for sale.
class Game:

    # Creates a game with the given name, seller and price in cents.
    def __init__(self, name, seller, price):
        self.name = name
        self.seller = seller
        self.price = price
