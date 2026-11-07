#ifndef DISTRIBUTIONSYSTEM_H
#define DISTRIBUTIONSYSTEM_H

#include "User.h"
#include "Game.h"
#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>

/**
 * The main controller for the games distribution system.
 *
 * Reads one transaction per line from standard input, dispatches it to a
 * handler, and keeps a session log that is written to a file on logout.
 *
 * Only one user may be logged in at a time. Login loads the accounts, games,
 * and collection files. Logout writes the session log and clears all state.
 */
class DistributionSystem {
private:
    // --- Session state (cleared on logout) ---
    User* currentUser;                              // Logged-in user, or nullptr
    std::map<std::string, User> users;              // Accounts, keyed by username
    std::map<std::string, Game> games;              // Games, keyed by title
    std::set<std::pair<std::string, std::string>> owned;  // (title, username) pairs
    std::set<std::string> newGames;                 // Titles listed this session
    std::set<std::string> deletedUsers;             // Usernames deleted this session
    std::map<std::string, double> creditAdded;      // Credit added per user this session
    std::vector<std::string> transactionLog;        // Log lines for this session

    // --- File paths from the command line ---
    std::string accountsFile;
    std::string gamesFile;
    std::string collectionFile;
    std::string transactionFile;

    // --- File and state helpers ---
    bool readLine(std::string& out);
    void readAccountsFile();
    void readGamesFile();
    void readCollectionFile();
    void writeTransactionFile();
    void clearSession();

    // --- Transaction handlers ---
    void processLogin();
    void processLogout();
    void processCreate();
    void processDelete();
    void processSell();
    void processBuy();
    void processRefund();
    void processAddCredit();

public:
    /**
     * Stores the file paths. Opens no files.
     * @param accounts     accounts input file
     * @param games        games input file
     * @param collection   game collection input file
     * @param transaction  output file for the session log (written on logout)
     */
    DistributionSystem(const std::string& accounts, const std::string& games,
                       const std::string& collection, const std::string& transaction);

    /** Runs the main loop until standard input ends. */
    void run();
};

#endif
