# Connect Four

## The Application

We are building a Connect Four game that players can play through a GUI or the terminal. Players take turns dropping pieces into columns on the game board. The application includes features such as saving and loading games, win and draw detection, move history, undo, a hint system, and a leaderboard. Also, a client and server communicate using TCP sockets in order to handle save and load requests.

## Features (Current)

- Connect Four board displayed in the GUI and terminal, with pieces dropped into columns 1–7.
- Switching turns between players.
- Win and draw detection.
- Save and load a game using a JSON file.
- Move history and the ability to undo moves.
- Hint system that recommends a good column based on possible moves.
- Leaderboard saved to and loaded from a CSV file.
- Leaderboard window built with Tkinter.
- Startup menu with options to play a game, view the leaderboard, or quit.
- --stats-file command-line option to choose where the leaderboard is saved.
- --load command-line option to automatically load a previously saved game when starting the application.
- Client and server communication using TCP sockets for save and load requests.

## Additional Command-Line Options

- --win-length command-line option in win_check.py to choose the number of consecutive pieces required to win (3–7) when running that file directly.

## Planned Features

- AI opponent that can play against the user.
- Automatically recording game results on the leaderboard.
- Game rooms and full multiplayer networking, allowing players to connect and play against each other.

## How to Play

1. Run the application using `python main.py`.
2. At the startup menu, enter:
   - `1` to play a game in the GUI.
   - `2` to play a game in the terminal.
   - `3` to view the leaderboard.
   - `4` to quit.
3. During a game, enter a column number from 1 to 7 to drop a piece.
4. Use the available game controls to undo a move or request a hint.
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

Our Connect Four project has four main components the client, server, game engine, and storage.

**Client:** The client is what the players interact with. We have a GUI made with Tkinter and a terminal version. Players can make moves, undo moves, request hints, and save or load games.

**Server:** The server handles save and load requests from the client using sockets and TCP connections. The client sends requests in JSON format, and the server processes them and sends back a response. The server runs in the background so that the GUI can still be used normally.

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