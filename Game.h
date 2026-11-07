##ifndef GAME_H
#define GAME_H

#include <string>
#include <iomanip>
#include <sstream>

/**
 * A game listed for sale.
 *
 * Holds the title, the username of the seller who listed it, and its price.
 */
class Game {
private:
    std::string title;   // Game title, up to 25 characters
    std::string seller;  // Username of the user who listed the game
    double price;        // Sale price

public:
    /**
     * Creates a game listing.
     * @param t  game title
     * @param s  seller's username
     * @param p  price
     */
    Game(const std::string& t, const std::string& s, double p)
        : title(t), seller(s), price(p) {}

    /** Creates an empty placeholder (needed for map default construction). */
    Game() : title(""), seller(""), price(0.0) {}

    /** @return the game title. */
    std::string getTitle() const { return title; }

    /** @return the seller's username. */
    std::string getSeller() const { return seller; }

    /** @return the price as a number. */
    double getPrice() const { return price; }

    /**
     * Formats the price as it appears in the files: 6 characters, two
     * decimals, left-padded with zeros (e.g. 12.5 -> "012.50").
     * @return the 6-character price string
     */
    std::string formatPrice() const {
        std::ostringstream oss;
        oss << std::fixed << std::setprecision(2) << price;
        std::string result = oss.str();
        while (result.length() < 6) {
            result = "0" + result;
        }
        return result;
    }
};

#endif
