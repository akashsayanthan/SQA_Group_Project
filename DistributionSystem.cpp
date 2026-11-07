#include "DistributionSystem.h"
#include <cstdlib>
#include <iomanip>
#include <fstream>
#include <iostream>
#include <sstream>

namespace {

// Field widths used by the fixed-width files and the session log.
const size_t USER_WIDTH = 15;
const size_t GAME_WIDTH = 27;
const double MAX_BALANCE = 999999.00;
const double MAX_ADD_PER_SESSION = 1000.00;
const double MAX_PRICE = 999.99;

// Removes spaces, tabs, and carriage returns from both ends of a string.
std::string trim(const std::string& s) {
    size_t begin = s.find_first_not_of(" \t\r\n");
    if (begin == std::string::npos) return "";
    size_t end = s.find_last_not_of(" \t\r\n");
    return s.substr(begin, end - begin + 1);
}

// Returns the trimmed text at [pos, pos+len), or "" if the line is too short.
std::string field(const std::string& line, size_t pos, size_t len) {
    if (pos >= line.size()) return "";
    return trim(line.substr(pos, len));
}

// Pads a string with spaces on the right to the given width.
std::string padRight(const std::string& s, size_t width) {
    std::string result = s;
    if (result.size() < width) result.append(width - result.size(), ' ');
    return result;
}

// Formats a money amount with two decimals and left zero-padding to width.
std::string formatMoney(double value, size_t width) {
    std::ostringstream oss;
    oss << std::fixed << std::setprecision(2) << value;
    std::string result = oss.str();
    while (result.size() < width) result = "0" + result;
    return result;
}

// Formats a money amount with two decimals and no padding (for messages).
std::string money(double value) {
    std::ostringstream oss;
    oss << std::fixed << std::setprecision(2) << value;
    return oss.str();
}

// Returns true if text is a positive number with at most two decimal places.
// Stores the value in out.
bool parsePositiveAmount(const std::string& text, double& out) {
    std::string t = trim(text);
    if (t.empty()) return false;
    size_t dot = t.find('.');
    if (dot != std::string::npos && t.size() - dot - 1 > 2) return false;
    char* end = nullptr;
    out = std::strtod(t.c_str(), &end);
    return *end == '\0' && out > 0.0;
}

} // namespace

DistributionSystem::DistributionSystem(const std::string& accounts, const std::string& games,
                                       const std::string& collection, const std::string& transaction)
    : currentUser(nullptr), accountsFile(accounts), gamesFile(games),
      collectionFile(collection), transactionFile(transaction) {}

/**
 * Main loop. Prints the transaction prompt, reads one line, and dispatches it.
 * The loop ends when standard input runs out.
 */
void DistributionSystem::run() {
    std::string code;
    while (true) {
        std::cout << "Enter transaction:" << std::endl;
        if (!readLine(code)) break;
        if (code.empty()) continue;

        if (code == "login") {
            processLogin();
        } else if (code == "logout") {
            processLogout();
        } else if (code == "create") {
            processCreate();
        } else if (code == "delete") {
            processDelete();
        } else if (code == "sell") {
            processSell();
        } else if (code == "buy") {
            processBuy();
        } else if (code == "refund") {
            processRefund();
        } else if (code == "addcredit") {
            processAddCredit();
        } else {
            std::cout << "Error: '" << code << "' is not a valid transaction." << std::endl;
        }
    }
}

/**
 * Reads one whole line from standard input, trimmed. Names and titles can
 * contain spaces, so every input is read as a line.
 * @return false when there is no more input
 */
bool DistributionSystem::readLine(std::string& out) {
    std::string line;
    if (!std::getline(std::cin, line)) return false;
    out = trim(line);
    return true;
}

/**
 * Loads the accounts file into the users map. Each line is 28 characters:
 * username (15), space, type (2), space, credit (9). Stops at the END line.
 */
void DistributionSystem::readAccountsFile() {
    std::ifstream file(accountsFile);
    std::string line;
    while (std::getline(file, line)) {
        if (field(line, 0, 3) == "END") break;
        std::string username = field(line, 0, USER_WIDTH);
        if (username.empty()) continue;
        std::string type = field(line, 16, 2);
        double credit = std::strtod(field(line, 19, 9).c_str(), nullptr);
        users[username] = User(username, type, credit);
    }
}

/**
 * Loads the games file. Each line is 49 characters: title (27), seller (15),
 * a space, and price (6). Stops at the END line.
 */
void DistributionSystem::readGamesFile() {
    std::ifstream file(gamesFile);
    std::string line;
    while (std::getline(file, line)) {
        if (field(line, 0, 3) == "END") break;
        std::string title = field(line, 0, GAME_WIDTH);
        if (title.empty()) continue;
        std::string seller = field(line, GAME_WIDTH, USER_WIDTH);
        double price = std::strtod(field(line, 43, 6).c_str(), nullptr);
        games[title] = Game(title, seller, price);
    }
}

/**
 * Loads the collection file. Each line is 42 characters: game title (27)
 * followed by the owner's username (15). Stops at the END line.
 */
void DistributionSystem::readCollectionFile() {
    std::ifstream file(collectionFile);
    std::string line;
    while (std::getline(file, line)) {
        if (field(line, 0, 3) == "END") break;
        std::string title = field(line, 0, GAME_WIDTH);
        std::string username = field(line, GAME_WIDTH, USER_WIDTH);
        if (title.empty() || username.empty()) continue;
        owned.insert(std::make_pair(title, username));
    }
}

/**
 * Overwrites the output file with every record logged so far in this run.
 * Records from all sessions stay in the file, in order.
 */
void DistributionSystem::writeTransactionFile() {
    std::ofstream file(transactionFile);
    for (const auto& entry : transactionLog) {
        file << entry << std::endl;
    }
}

/** Resets all session state. Called on logout and after a failed login. */
void DistributionSystem::clearSession() {
    currentUser = nullptr;
    users.clear();
    games.clear();
    owned.clear();
    newGames.clear();
    deletedUsers.clear();
    creditAdded.clear();
    // transactionLog is kept: it holds every session's records for the run.
}

/**
 * Handles "login". Prompts for a username and loads all three data files.
 * Fails if someone is already logged in or the username does not exist.
 */
void DistributionSystem::processLogin() {
    if (currentUser != nullptr) {
        std::cout << "Error: a user is already logged in." << std::endl;
        return;
    }

    std::cout << "Enter username:" << std::endl;
    std::string username;
    readLine(username);

    readAccountsFile();
    readGamesFile();
    readCollectionFile();

    if (users.find(username) == users.end()) {
        std::cout << "Error: user '" << username << "' does not exist." << std::endl;
        clearSession();
        return;
    }

    currentUser = &users[username];
    std::cout << "Login successful. Welcome, " << username << "." << std::endl;
}

/**
 * Handles "logout". Adds the "00" end-of-session record with the user's final
 * balance, writes the session log to the output file, and clears the session.
 */
void DistributionSystem::processLogout() {
    if (currentUser == nullptr) {
        std::cout << "Error: you must log in first." << std::endl;
        return;
    }

    transactionLog.push_back("00 " + padRight(currentUser->getName(), USER_WIDTH) + " " +
                             currentUser->getType() + " " + currentUser->formatCredit());
    writeTransactionFile();

    std::cout << "Logout successful." << std::endl;
    clearSession();
}

/**
 * Handles "create" (admin only). Validates the new username and type, adds the
 * user with zero credit, and logs a "01" record.
 */
void DistributionSystem::processCreate() {
    if (currentUser == nullptr) {
        std::cout << "Error: you must log in first." << std::endl;
        return;
    }
    if (currentUser->getType() != "AA") {
        std::cout << "Error: permission denied." << std::endl;
        return;
    }

    std::cout << "Enter new username:" << std::endl;
    std::string username;
    readLine(username);

    if (username.empty()) {
        std::cout << "Error: username cannot be empty." << std::endl;
        return;
    }
    if (username.length() > USER_WIDTH) {
        std::cout << "Error: username must be at most 15 characters." << std::endl;
        return;
    }
    if (username == "END") {
        std::cout << "Error: 'END' is a reserved name." << std::endl;
        return;
    }
    if (users.find(username) != users.end()) {
        std::cout << "Error: user '" << username << "' already exists." << std::endl;
        return;
    }

    std::cout << "Enter user type (AA, FS, BS, SS):" << std::endl;
    std::string type;
    readLine(type);
    if (type != "AA" && type != "FS" && type != "BS" && type != "SS") {
        std::cout << "Error: invalid user type." << std::endl;
        return;
    }

    users[username] = User(username, type, 0.0);
    transactionLog.push_back("01 " + padRight(username, USER_WIDTH) + " " + type + " " +
                             formatMoney(0.0, 9));
    std::cout << "User '" << username << "' created." << std::endl;
}

/**
 * Handles "delete" (admin only). Removes another user from the session and
 * logs a "02" record with that user's balance at the time of deletion.
 */
void DistributionSystem::processDelete() {
    if (currentUser == nullptr) {
        std::cout << "Error: you must log in first." << std::endl;
        return;
    }
    if (currentUser->getType() != "AA") {
        std::cout << "Error: permission denied." << std::endl;
        return;
    }

    std::cout << "Enter username to delete:" << std::endl;
    std::string username;
    readLine(username);

    if (users.find(username) == users.end()) {
        std::cout << "Error: user '" << username << "' does not exist." << std::endl;
        return;
    }
    if (username == currentUser->getName()) {
        std::cout << "Error: you cannot delete your own account." << std::endl;
        return;
    }

    const User& target = users[username];
    transactionLog.push_back("02 " + padRight(username, USER_WIDTH) + " " + target.getType() +
                             " " + target.formatCredit());
    users.erase(username);
    deletedUsers.insert(username);
    std::cout << "User '" << username << "' deleted." << std::endl;
}

/**
 * Handles "sell". Lists a new game for sale under the current user. Admins,
 * full-standard, and sell-standard users may sell. Logs a "03" record.
 */
void DistributionSystem::processSell() {
    if (currentUser == nullptr) {
        std::cout << "Error: you must log in first." << std::endl;
        return;
    }
    if (currentUser->getType() == "BS") {
        std::cout << "Error: permission denied." << std::endl;
        return;
    }

    std::cout << "Enter game name:" << std::endl;
    std::string title;
    readLine(title);

    if (title.empty()) {
        std::cout << "Error: game name cannot be empty." << std::endl;
        return;
    }
    if (title.length() > 25) {
        std::cout << "Error: game name must be at most 25 characters." << std::endl;
        return;
    }
    if (games.find(title) != games.end() || newGames.count(title) > 0) {
        std::cout << "Error: a game named '" << title << "' already exists." << std::endl;
        return;
    }

    std::cout << "Enter price:" << std::endl;
    std::string priceText;
    readLine(priceText);

    double price = 0.0;
    if (!parsePositiveAmount(priceText, price)) {
        std::cout << "Error: invalid price." << std::endl;
        return;
    }
    if (price > MAX_PRICE) {
        std::cout << "Error: price must not exceed 999.99." << std::endl;
        return;
    }

    const std::string seller = currentUser->getName();
    games[title] = Game(title, seller, price);
    newGames.insert(title);
    transactionLog.push_back("03 " + padRight(title, GAME_WIDTH - 1) + " " +
                             padRight(seller, USER_WIDTH) + " " + formatMoney(price, 6));
    std::cout << "Game '" << title << "' listed for sale at $" << money(price) << "." << std::endl;
}

/**
 * Handles "buy". The buyer pays the seller the listed price and owns the game
 * afterwards. Admins, full-standard, and buy-standard users may buy. Logs "04".
 */
void DistributionSystem::processBuy() {
    if (currentUser == nullptr) {
        std::cout << "Error: you must log in first." << std::endl;
        return;
    }
    if (currentUser->getType() == "SS") {
        std::cout << "Error: permission denied." << std::endl;
        return;
    }

    std::cout << "Enter game name:" << std::endl;
    std::string title;
    readLine(title);

    if (newGames.count(title) > 0) {
        std::cout << "Error: game '" << title << "' is not available until the next session."
                  << std::endl;
        return;
    }
    auto found = games.find(title);
    if (found == games.end()) {
        std::cout << "Error: game '" << title << "' does not exist." << std::endl;
        return;
    }
    if (deletedUsers.count(found->second.getSeller()) > 0) {
        std::cout << "Error: game '" << title << "' is no longer available." << std::endl;
        return;
    }

    std::cout << "Enter seller's username:" << std::endl;
    std::string sellerName;
    readLine(sellerName);

    const std::string buyerName = currentUser->getName();
    const Game& game = found->second;

    if (users.find(sellerName) == users.end()) {
        std::cout << "Error: user '" << sellerName << "' does not exist." << std::endl;
        return;
    }
    if (sellerName != game.getSeller()) {
        std::cout << "Error: '" << sellerName << "' is not the seller of '" << title << "'."
                  << std::endl;
        return;
    }
    if (sellerName == buyerName) {
        std::cout << "Error: you cannot buy your own game." << std::endl;
        return;
    }
    if (owned.count(std::make_pair(title, buyerName)) > 0) {
        std::cout << "Error: you already own '" << title << "'." << std::endl;
        return;
    }
    if (currentUser->getCredit() < game.getPrice()) {
        std::cout << "Error: insufficient credit to buy '" << title << "'." << std::endl;
        return;
    }

    currentUser->setCredit(currentUser->getCredit() - game.getPrice());
    User& seller = users[sellerName];
    seller.setCredit(seller.getCredit() + game.getPrice());
    owned.insert(std::make_pair(title, buyerName));

    transactionLog.push_back("04 " + padRight(title, GAME_WIDTH - 1) + " " +
                             padRight(sellerName, USER_WIDTH) + " " +
                             padRight(buyerName, USER_WIDTH) + " " +
                             formatMoney(game.getPrice(), 6));
    std::cout << "Purchased '" << title << "' from " << sellerName << " for $"
              << money(game.getPrice()) << "." << std::endl;
}

/**
 * Handles "refund" (admin only). Moves money from the seller to the buyer.
 * Logs a "05" record.
 */
void DistributionSystem::processRefund() {
    if (currentUser == nullptr) {
        std::cout << "Error: you must log in first." << std::endl;
        return;
    }
    if (currentUser->getType() != "AA") {
        std::cout << "Error: permission denied." << std::endl;
        return;
    }

    std::cout << "Enter buyer's username:" << std::endl;
    std::string buyerName;
    readLine(buyerName);
    if (users.find(buyerName) == users.end()) {
        std::cout << "Error: user '" << buyerName << "' does not exist." << std::endl;
        return;
    }

    std::cout << "Enter seller's username:" << std::endl;
    std::string sellerName;
    readLine(sellerName);
    if (buyerName == sellerName) {
        std::cout << "Error: buyer and seller must be different." << std::endl;
        return;
    }
    if (users.find(sellerName) == users.end()) {
        std::cout << "Error: user '" << sellerName << "' does not exist." << std::endl;
        return;
    }

    std::cout << "Enter refund amount:" << std::endl;
    std::string amountText;
    readLine(amountText);

    double amount = 0.0;
    if (!parsePositiveAmount(amountText, amount)) {
        std::cout << "Error: invalid amount." << std::endl;
        return;
    }

    if (users[buyerName].getCredit() + amount > MAX_BALANCE) {
        std::cout << "Error: account balance cannot exceed $999999.00." << std::endl;
        return;
    }
    if (users[sellerName].getCredit() < amount) {
        std::cout << "Error: seller '" << sellerName << "' has insufficient credit." << std::endl;
        return;
    }

    User& buyer = users[buyerName];
    User& seller = users[sellerName];
    buyer.setCredit(buyer.getCredit() + amount);
    seller.setCredit(seller.getCredit() - amount);

    transactionLog.push_back("05 " + padRight(buyerName, USER_WIDTH) + " " +
                             padRight(sellerName, USER_WIDTH) + " " + formatMoney(amount, 9));
    std::cout << "Refunded $" << money(amount) << " from " << sellerName << " to "
              << buyerName << "." << std::endl;
}

/**
 * Handles "addcredit". Adds credit to the current user's account. An admin is
 * also asked for a username and can add credit to any account. Limits: at most
 * $1000.00 added per account per session, and a balance cannot exceed $999999.00.
 * Logs a "06" record.
 */
void DistributionSystem::processAddCredit() {
    if (currentUser == nullptr) {
        std::cout << "Error: you must log in first." << std::endl;
        return;
    }

    std::cout << "Enter amount:" << std::endl;
    std::string amountText;
    readLine(amountText);

    double amount = 0.0;
    if (!parsePositiveAmount(amountText, amount)) {
        std::cout << "Error: invalid amount." << std::endl;
        return;
    }

    std::string targetName = currentUser->getName();
    if (currentUser->getType() == "AA") {
        std::cout << "Enter username:" << std::endl;
        readLine(targetName);
        if (users.find(targetName) == users.end()) {
            std::cout << "Error: user '" << targetName << "' does not exist." << std::endl;
            return;
        }
    }

    if (creditAdded[targetName] + amount > MAX_ADD_PER_SESSION) {
        std::cout << "Error: a maximum of $1000.00 can be added to an account per session."
                  << std::endl;
        return;
    }

    User& target = users[targetName];
    if (target.getCredit() + amount > MAX_BALANCE) {
        std::cout << "Error: account balance cannot exceed $999999.00." << std::endl;
        return;
    }

    target.setCredit(target.getCredit() + amount);
    creditAdded[targetName] += amount;
    transactionLog.push_back("06 " + padRight(targetName, USER_WIDTH) + " " + target.getType() +
                             " " + formatMoney(amount, 9));
    std::cout << "Added $" << money(amount) << " to " << targetName << "." << std::endl;
}
