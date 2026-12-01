# Connect Four

## The Application

We are building a Connect Four game that players can play through a GUI or the terminal. Players take turns dropping pieces into columns on the game board. The application includes features such as saving and loading games, win and draw detection, move history, undo, a hint system, and a leaderboard. Also, a client and server communicate using TCP sockets in order to handle save and load requests, and two players can play against each other online through a multiplayer server.

## Features (Current)

- Startup menu with options to play a game, view the leaderboard, play online, host an online game, or quit.
- Connect Four board displayed in the GUI and terminal, with pieces dropped into columns 1–7.
- Switching turns between players.
- Win and draw detection.
- Save and load a game using a JSON file.
- Move history and the ability to undo moves.
- Hint system that recommends a good column based on possible moves.
- AI opponent that can play against the user.
- Full multiplayer networking, allowing players to connect and play against each other.
- Automatically recording game results on the leaderboard.
- Leaderboard saved to and loaded from a CSV file.
- Leaderboard window built with Tkinter.
- Client and server communication using TCP sockets for save and load requests.
- Two-player online multiplayer over TCP sockets. One player hosts and two players join. The first to connect is X and the second is O.
- The multiplayer server uses one thread per player and a lock to protect the shared board.
- Moves are sent as plain text. The server checks the turn and the column, then detects wins and draws with WinChecker.
- Online game results are recorded on the leaderboard and saved to the CSV file.
- If a player disconnects during a game, the other player wins.
- --stats-file command-line option to choose where the leaderboard is saved.
- --load command-line option to automatically load a previously saved game when starting the application.

## Additional Command-Line Options

- --win-length command-line option in win_check.py to choose the number of consecutive pieces required to win (3–7) when running that file directly.
- --host and --port command-line options in main.py to choose the address and port used for online play (defaults 127.0.0.1 and 5050).

## Planned Features

- Game rooms to allow multiple games happening at a time.
- Leaderboard to work for the GUI when there is only one client.
- Player statistics to display the statistics of opposing players and players on the leaderboard.

## How to Play

1. Run the application using `python main.py`.
2. At the startup menu, enter:
   - `1` to play a game in the GUI.
   - `2` to play a game in the terminal.
   - `3` to view the leaderboard.
   - `4` to play a game online.
   - `5` to host an online game
   - `6` to quit.
3. During a game, select a column number from 1 to 7 to drop a piece.
4. Use the available game controls to undo a move, request a hint, or play against an AI opponent.
5. Use the save and load options to save or restore a game.

## The Team

| Full Name | GitHub Username |
|---|---|
| Alvin Joji John | [@Alvin1332](https://github.com/Alvin1332) |
| Caleb Van Kampen | [@calebvk17](https://github.com/calebvk17) |
| Loaghan Vivares | [@LoaghanV](https://github.com/LoaghanV) |

**Note:** Be sure to [add all group members as collaborators to this repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).

## Running It

To start the application, run:

```bash
python main.py
```

## Design

Our Connect Four project has four main components the client, server, multiplayer, game engine, and storage.

**Client:** The client is what the players interact with. We have a GUI made with Tkinter and a terminal version. Players can make moves, undo moves, request hints, and save or load games.

**Server:** The server handles save and load requests from the client using sockets and TCP connections. The client sends requests in JSON format, and the server processes them and sends back a response. The server runs in the background so that the GUI can still be used normally.

**Multiplayer:** The multiplayer server (`MultiplayerServer` in `multiplayer_server.py`) waits for two TCP connections. Each client's first message is its name. The first connection plays X and the second plays O. The server then starts one thread per player, and each thread waits on its own player's socket, so one player waiting never blocks the other. A `threading.Lock` protects the shared board and turn so two moves can never change it at the same time. A move is the column number sent as plain text. The server checks that it is that player's turn and that the column is not full, places the piece with `Move`, checks for a win or draw with `WinChecker`, and sends both players the updated board as text made of X and O. Messages end with YOUR TURN or GAME OVER so the client (`multiplayer_client.py`) knows when to ask for a column or stop. Results are recorded on the `Leaderboard` and saved. This server is separate from the save/load server, which uses port 5000, while multiplayer uses port 5050. Each time the server is started it runs one game, and online play is terminal-only.

**Game Engine:** The game engine handles how the game works. The Board class manages the board, the Move class handles player moves and turns, and the WinChecker class checks for wins and draws. The hint system also looks at possible moves and recommends a good column.

**Storage:*** We use JSON and CSV files to save information. savegame.json stores the current board and move history. leaderboard.csv stores player wins, losses, and draws. This allows the game and player statistics to be saved and loaded even after the program closes.

## Big-O Analysis

One of the main algorithms we used is the hint system. It checks for possible winning moves, blocks the opponent from winning, and scores different board positions to recommend a good move.

The algorithm most closely aligns with O(n^2) because it uses nested loops to scan the board and evaluate possible moves. This means that the amount of work increases as the board gets larger. Since our Connect Four board is only 6 rows by 7 columns, the algorithm is efficient enough to provide suggestions without slowing down the game.

## Required Files

| File | Description |
|---|---|
| [MILESTONES.md](MILESTONES.md) | **Project requirements** – all four milestones and their deadlines. |
| [CONTRIBUTIONS.md](CONTRIBUTIONS.md) | Who owns each part of the project and which commits demonstrate each member's contributions. |
| [AI-USAGE.md](AI-USAGE.md) | The AI policy and your team's disclosure. |

---

> **This file is yours.** The sections above are part of your Milestone 0 write-up. Fill them in together and complete the contributions table in `CONTRIBUTIONS.md` at the same time.
>
> From Milestone 1 onward, expand the "The Application" and "Running It" sections into a complete README for your project. Keep the team table, technical plan, and required file references updated.