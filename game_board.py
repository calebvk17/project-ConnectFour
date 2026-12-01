import json
import tkinter as tk
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from ai_network import handle_ai_request
from ai_gui import AIGameController

# Handles the game board
class Board:

    def __init__(self):
        # Set the number of rows and columns on the board
        self.rows = 6
        self.cols = 7

        # Create an empty 6 by 7 game board
        self.board = [
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "]
        ]
    
    # Clears the board and makes every spot empty again
    def reset(self):
        self.board = [
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "],
            [" ", " ", " ", " ", " ", " ", " "]
        ]

    def display_board(self):
        print("\n  1 2 3 4 5 6 7")

        for row in self.board:
            print("| " + " ".join(row) + " |")

# Handles player turns and placing pieces on the board
class Move:

    def __init__(self):
        # X and O are the two players
        self.players = ["X", "O"]
        self.current_player = 0
        self.rows = 6

        # Stack to keep track of previous moves
        self.move_history = []

    # Check if the player chooses to save, load or place a piece
    def get_move(self):
        # Keep asking until the player enters a valid option
        while True:

            # Get the current player's symbol
            player = self.players[self.current_player]

            # Ask the player to choose a column
            choice = input(f"\nPlayer {player}, choose a column (1-7), or type 'save' or 'load': ").strip().lower()

            # Allow the player to save or load a game
            if choice == "save" or choice == "load":
                return choice

            # Check if the player entered a valid column
            if choice in ["1", "2", "3", "4", "5", "6", "7"]:

                # Convert 1-7 into Python indexes 0-6
                return int(choice) - 1

            print("Invalid input. Enter in a column from 1 to 7.")

    # Recursively looks for an empty spot in the selected column 
    def find_open_row(self, board, column, row):
        # Stop searching if there are no more rows left
        if row < 0:
            return None

        # Return the row if the spot is empty
        if board.board[row][column] == " ":
            return row

        # Check the row above until an empty spot is found
        return self.find_open_row(board, column, row - 1)

    # Places the current player's piece in the selected column
    def make_move(self, board, column):
        # Find the lowest empty spot in the column
        row = self.find_open_row(board, column, self.rows - 1)

        # Place the player's piece if an empty spot was found
        if row != None:
            board.board[row][column] = self.players[self.current_player]

            # Push the new move onto the stack
            self.move_history.append((row, column, self.current_player))

        return row

    # Checks if the selected column has space for another piece
    def is_valid_move(self, board, column):
        return board.board[0][column] == " "

    # Switches between player X and player O
    def switch_player(self):
        self.current_player = 1 - self.current_player

    # Undoes the most recent move
    def undo_move(self, board):
        if len(self.move_history) > 0:

            # Pop the most recent move off of the stack
            row, column, player = self.move_history.pop()

            # Make that position empty again
            board.board[row][column] = " "

            # Return the turn to the previous player
            self.current_player = player

            return True

        return False

    # Checks if placing a place in a column would create four in a row
    def would_win(self, board, column, symbol):
        row = self.find_open_row(board, column, self.rows - 1)

        if row == None:
            return False

        # Temporarily place the piece
        board.board[row][column] = symbol

        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        won = False

        for dr, dc in directions:

            count = 1

            # Check both directions from the placed piece
            for direction in [1, -1]:

                r = row + dr * direction
                c = column + dc * direction

                while (0 <= r < board.rows and 0 <= c < board.cols and board.board[r][c] == symbol):

                    count += 1

                    r += dr * direction
                    c += dc * direction

            if count >= 4:
                won = True

        # Remove the temporary piece
        board.board[row][column] = " "

        return won

    # Gives a score to a possible board position
    def evaluate_board(self, board, symbol):
        opponent = self.players[1 - self.current_player]

        score = 0

        # Give the centre column extra points
        for row in range(board.rows):

            if board.board[row][3] == symbol:
                score += 3

        # Check every possible group of four spaces
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for row in range(board.rows):
            for col in range(board.cols):
                for dr, dc in directions:

                    cells = []

                    for i in range(4):

                        r = row + dr * i
                        c = col + dc * i

                        if 0 <= r < board.rows and 0 <= c < board.cols:
                            cells.append(board.board[r][c])

                    if len(cells) == 4:

                        own = 0
                        enemy = 0
                        empty = 0

                        for cell in cells:

                            if cell == symbol:
                                own += 1
                            elif cell == opponent:
                                enemy += 1
                            elif cell == " ":
                                empty += 1

                        # Reward groups that could lead to four in a row
                        if enemy == 0:

                            if own == 3 and empty == 1:
                                score += 100
                            elif own == 2 and empty == 2:
                                score += 10
                            elif own == 1 and empty == 3:
                                score += 1

                        # Check positions where the opponent has three connected pieces
                        if own == 0 and enemy == 3 and empty == 1:
                            score -= 80

        return score
    
    # Finds the best column to recommend to the player
    def get_hint_column(self, board):
        player = self.players[self.current_player]
        opponent = self.players[1 - self.current_player]

        # Find all columns that still have space
        available_columns = []

        for col in range(board.cols):

            if self.is_valid_move(board, col):
                available_columns.append(col)

        if len(available_columns) == 0:
            return None

        # First, check if the player can win immediately
        for col in available_columns:

            if self.would_win(board, col, player):
                return col

        # Check if the opponent can win on their next turn
        opponent_wins = []

        for col in available_columns:

            if self.would_win(board, col, opponent):
                opponent_wins.append(col)

        # Block an immediate opponent win if possible
        if len(opponent_wins) == 1:
            return opponent_wins[0]

        # Check every possible move and give it a score
        best_column = None
        best_score = -1000000

        for col in available_columns:

            row = self.find_open_row(board, col, self.rows - 1)

            # Temporarily place the player's piece
            board.board[row][col] = player

            # Check how many winning moves the opponent would have
            opponent_threats = 0

            for next_col in range(board.cols):
                if self.is_valid_move(board, next_col):
                    if self.would_win(board, next_col, opponent):
                        opponent_threats += 1

            # Evaluate the resulting board
            score = self.evaluate_board(board, player)

            # Discourage moves that allow the opponent to win
            score -= opponent_threats * 1000

            # Prefer the move with the highest score
            if score > best_score:
                best_score = score
                best_column = col

            # Remove the temporary piece
            board.board[row][col] = " "

        return best_column

# Handles saving and loading the game using a .json file
class SaveLoad:

    # Saves the current board and player turn to a .json file
    def save_game(self, board, move):
        # Stores the board and current player in a dictionary
        saved_data = {
            "board": board.board,
            "current_player": move.current_player,
            "move_history": move.move_history
        }

        try:
            with open("savegame.json", "w") as file:
                json.dump(saved_data, file)

            return True

        except OSError:
            return False
        
    # Loads the previously saved game from the .json file
    def load_game(self, board, move):
        try:
            # Open the file and read the saved game data
            with open("savegame.json") as file:
                saved_data = json.load(file)

            # Restore the board and whose turn it is
            board.board = saved_data["board"]
            move.current_player = saved_data["current_player"]

            # Restore the move history
            move.move_history = []

            # Add each saved move back onto the stack
            for item in saved_data.get("move_history", []):
                move.move_history.append((item[0], item[1], item[2]))

            return True
        
        # Return False if there is no saved game file
        except Exception:
            return False

# Sends save and load requests to the server
class GameClient:

    def __init__(self, host="127.0.0.1", port=5000):
        self.host = host
        self.port = port
        self.client = None
        self.connection_file = None

    # Connects to the server
    def connect_to_server(self):
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((self.host, self.port))
            self.connection_file = self.client.makefile("rb")

            return True

        except OSError:
            self.close_connection()
            return False

    # Sends a message and receives a response
    def send_message(self, message):
        if self.connection_file == None:
            return None
        
        try:
            # Convert the message into JSON
            message = json.dumps(message).encode("utf-8") + b"\n"

            # Send the message to the server
            self.client.sendall(message)

            # Receive the server response
            data = self.connection_file.readline()

            if not data:
                return None

            # Convert the response into a dictionary
            return json.loads(data.decode("utf-8"))

        except Exception:
            print("Could not send or receive message.")
            return None

    # Requests the server to save the game
    def save_game(self, game_data):
        return self.send_message({
            "type": "save_game",
            "data": game_data
        })

    # Requests the server to load the game
    def load_game(self):
        return self.send_message({
            "type": "load_game"
        })

    # Closes the client connection
    def close_connection(self):
        if self.connection_file != None:
            self.connection_file.close()
            self.connection_file = None

        if self.client != None:
            self.client.close()
            self.client = None

# Handles socket requests from clients
class GameServer:

    def __init__(self, board, move, saved_load, host="127.0.0.1", port=5000):
        self.board = board
        self.move = move
        self.saved_load = saved_load
        self.host = host
        self.port = port
        self.server = None

        # Used to tell the GUI when the server is ready
        self.server_ready = False

        self.server_started = False

        # Used to stop the server
        self.stop_server = False

    # Starts the server
    def start_server(self):
        try:
            # Create a TCP socket
            self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

            # Bind the server to its address
            self.server.bind((self.host, self.port))

            # Listen for client connections
            self.server.listen()

            # Allow the accept loop to check whether it should stop
            self.server.settimeout(0.5)

            # Tell the GUI that the server is ready
            self.server_started = True
            self.server_ready = True

            print("Server started. Waiting for a client...")

            # Keep accepting clients until the server is stopped
            while self.stop_server == False:

                try:

                    connection, address = self.server.accept()

                    print(f"Client connected: {address}")

                    # Handle messages from the client
                    self.handle_client(connection)

                except TimeoutError:
                    pass

                except OSError:

                    if not self.stop_server:
                        print("Could not accept client connection.")

                    break

        except OSError:
            print("Could not start the server.")

            self.server_started = False
            self.server_ready = True

        if self.server != None:

            self.server.close()
            self.server = None

        print("Server closed.")

    # Receives and handles client messages
    def handle_client(self, connection):
        try:
            # Create a file-like connection
            with connection.makefile("rwb") as connection_file:

                while True:

                    # Receive one complete message
                    data = connection_file.readline()

                    if not data:
                        break

                    try:

                        # Convert the message into a dictionary
                        message = json.loads(data.decode("utf-8"))

                        # Handle the client's request
                        response = self.handle_message(message)

                    except Exception:

                        response = {
                            "success": False,
                            "message": "Invalid client message."
                        }

                    # Convert the response into JSON
                    response = json.dumps(response).encode("utf-8") + b"\n"

                    # Send the response back to the client
                    connection_file.write(response)
                    connection_file.flush()

                connection_file.close()

        except OSError:
            print("Could not handle client message.")

        connection.close()
        print("Client disconnected.")

    # Handles save and load requests
    def handle_message(self, message):
        if type(message) != dict:
            return {
                "success": False,
                "message": "Invalid message."
            }

        message_type = message.get("type")

        # Forward AI move requests to the AI handler
        if message_type == "ai_move":
            return handle_ai_request(message)

        # Handle a save request
        if message_type == "save_game":

            game_data = message.get("data")

            if type(game_data) != dict:
                return {
                    "success": False,
                    "message": "Invalid game data."
                }


            try:
                self.board.board = game_data["board"]
                self.move.current_player = game_data["current_player"]

                self.move.move_history = []

                for item in game_data.get("move_history", []):
                    self.move.move_history.append((item[0], item[1], item[2]))

                # Use SaveLoad to save the game
                if self.saved_load.save_game(self.board, self.move):

                    return {
                        "success": True,
                        "message": "Game saved successfully."
                    }

                return {
                    "success": False,
                    "message": "Could not save the game."
                }

            except Exception:
                return {
                    "success": False,
                    "message": "Invalid game data."
                }

        # Handle a load request
        elif message_type == "load_game":

            # Use SaveLoad to load the game
            if self.saved_load.load_game(self.board, self.move):

                return {
                    "success": True,
                    "message": "Game loaded successfully.",
                    "board": self.board.board,
                    "current_player": self.move.current_player,
                    "move_history": self.move.move_history
                }

            return {
                "success": False,
                "message": "Could not load the game."
            }

        return {
            "success": False,
            "message": "Unknown message type."
        }

    # Closes the server
    def close_server(self):
        self.stop_server = True

        if self.server != None:
            try:
                self.server.close()
            except OSError:
                pass

# Creates the Connect Four game window using Tkinter
class GameGUI(tk.Tk):

    def __init__(self, board, move, saved_load, load_on_start=False):
        super().__init__()

        # Store the game objects so that they can be used throughout the class
        self.board = board
        self.move = move
        self.saved_load = saved_load
        
        self.game_over = False
        # Initialize the AI gameplay controller
        self.ai_game = AIGameController(self)
        self.resizable(False, False)

        # Starts the server in the background
        self.executor = ThreadPoolExecutor(max_workers=1)

        # Handles save/load requests in the background
        self.file_executor = ThreadPoolExecutor(max_workers=1)
        self.save_load_future = None
        self.save_load_type = None

        self.game_server = GameServer(
            self.board,
            self.move,
            self.saved_load
        )

        self.server_future = self.executor.submit(self.game_server.start_server)

        # Wait briefly for the server to start
        attempts = 0

        while self.game_server.server_ready == False and attempts < 30:
            time.sleep(0.1)
            attempts += 1

        # Connect the client to the server
        self.game_client = GameClient()

        self.client_connected = False

        if self.game_server.server_started == True:
            self.client_connected = self.game_client.connect_to_server()

        # Set the title of the game window
        self.title("Connect Four")

        # Display whose turn it is at the top of the window
        self.status = tk.Label(
            self,
            text="Player X's turn",
            font=("Arial", 18, "bold")
        )

        self.status.grid(row=0, column=0, columnspan=7, pady=15)

        # Create a button for each column so players can drop their pieces
        self.column_buttons = []

        for col in range(self.board.cols):

            button = tk.Button(
                self,
                text=f"Column {col + 1}",
                font=("Arial", 10),
                command=lambda c=col: self.play_move(c)
            )

            button.grid(row=1, column=col, padx=3, pady=5)

            # Keep track of all the column buttons
            self.column_buttons.append(button)

        # Create the labels that display the pieces on the game board
        self.cell_labels = []

        for row in range(self.board.rows):

            label_row = []

            for col in range(self.board.cols):

                cell = tk.Label(
                    self,
                    text=" ",
                    font=("Arial", 22, "bold"),
                    width=4,
                    height=2,
                    bg="white",
                    relief="solid"
                )

                # Position each cell in the correct row and column
                cell.grid(
                    row=row + 2,
                    column=col,
                    padx=3,
                    pady=3
                )

                label_row.append(cell)

            self.cell_labels.append(label_row)

        # Button to save a game
        tk.Button(
            self,
            text="Save Game",
            command=self.save_game,
            width=12
        ).grid(row=8, column=0, padx=3, pady=15)

        # Button to load a previously saved game
        tk.Button(
            self,
            text="Load Game",
            command=self.load_game,
            width=12
        ).grid(row=8, column=1, padx=3, pady=15)

        # Button to start a new game
        tk.Button(
            self,
            text="New Game",
            command=self.new_game,
            width=12
        ).grid(row=8, column=2, padx=3, pady=15)

        # Button to undo the most recent move
        tk.Button(
            self,
            text="Undo",
            command=self.undo_move,
            width=12
        ).grid(row=8, column=3, padx=3, pady=15)

        # Button to give the player a suggested column
        tk.Button(
            self,
            text="Hint",
            command=self.show_hint,
            width=12
        ).grid(row=8, column=4, padx=3, pady=15)

        # Button to close the game window
        tk.Button(
            self,
            text="Quit",
            command=self.quit_game,
            width=12
        ).grid(row=8, column=5, columnspan=2, padx=3, pady=15)

         #Button to play against the AI
        tk.Button(
            self,
            text="Play vs AI",
            command=self.ai_game.start_ai_game
        ).grid(row=9, column=0, columnspan=7, sticky="ew")
        
        # Update the board so it displays the current game state
        self.refresh_board()

        # Display connection status
        if self.client_connected == False:
            self.status.config(text="Could not connect to game server.")
        else:
            self.status.config(text="Connected! Player X's turn.")

        # Load a saved game if requested
        if load_on_start:
            self.load_game()

        # Make sure that the Quit button cleanup also runs
        self.protocol("WM_DELETE_WINDOW", self.quit_game)

    # Handles a player clicking one of the column buttons
    def play_move(self, column):

        # Use the AI controller when AI mode is enabled
        if self.ai_game.ai_mode:
            self.ai_game.play_move(column)
            return

        # Do not allow any more moves if the game is over
        if self.game_over == True:
            return

        # Check if the selected column has an empty spot
        if self.move.is_valid_move(self.board, column):

            # Place the current player's piece on the board
            self.move.make_move(self.board, column)

            # Update the GUI so that it shows the new piece
            self.refresh_board()

            # Check whether the current player has won or drawn
            player = self.move.players[self.move.current_player]

            if self.ai_game.check_game_over(player):
                return

            # Switch to the other player's turn
            self.move.switch_player()
            player = self.move.players[self.move.current_player]

            # Update the message at the top of the window
            self.status.config(text=f"Player {player}'s turn")
        else:
            # Let the player know that the selected column is full
            self.status.config(text=f"Column {column + 1} is full! Choose another column.")

    # Updates the GUI to match what is currently on the game board
    def refresh_board(self):
        for row in range(self.board.rows):

            for col in range(self.board.cols):

                # Get the value stored in the current board cell
                value = self.board.board[row][col]

                # Give player X's pieces the colour red
                if value == "X":
                    text_color = "red"
                # Give player O's pieces the colour blue
                elif value == "O":
                    text_color = "blue"
                else:
                    text_color = "black"

                # Update the cell with the correct piece and colour
                self.cell_labels[row][col].config(
                    text=value,
                    fg=text_color
                )

        # Enable the column buttons again
        for button in self.column_buttons:
            button.config(state="normal")

        # Keep the buttons disabled if the game is over
        if self.game_over == True:

            for button in self.column_buttons:
                button.config(state="disabled")

    # Saves the game using a background thread
    def save_game(self):

        # Prevent conflicting actions while the AI is thinking
        if self.ai_game.worker.future is not None:
            return

        # Prevent save/load from disrupting AI gameplay
        if self.ai_game.ai_mode:
            self.status.config(text="Save/load unavailable in AI mode.")
            return

        # Check the server connection
        if self.client_connected == False:
            self.status.config(text="Not connected to the game server.")
            return

        # Prevent overlapping save/load requests
        if self.save_load_future != None:
            self.status.config(text="Please wait for the current request.")
            return

        # Collect the current game information
        game_data = {
            "board": [row[:] for row in self.board.board],
            "current_player": self.move.current_player,
            "move_history": self.move.move_history[:]
        }

        # Send the save request in a background thread
        self.save_load_future = self.file_executor.submit(
            self.game_client.save_game,
            game_data
        )

        self.save_load_type = "save"
        self.status.config(text="Saving game...")
        self.after(100, self.check_save_load)

    # Loads the game using a background thread
    def load_game(self):

        # Prevent conflicting actions while the AI is thinking
        if self.ai_game.worker.future is not None:
            return

        # Prevent save/load from disrupting AI gameplay
        if self.ai_game.ai_mode:
            self.status.config(text="Save/load unavailable in AI mode.")
            return

        # Check the server connection
        if self.client_connected == False:
            self.status.config(text="Not connected to the game server.")
            return

        # Prevent overlapping save/load requests
        if self.save_load_future != None:
            self.status.config(text="Please wait for the current request.")
            return

        # Send the load request in a background thread
        self.save_load_future = self.file_executor.submit(self.game_client.load_game)

        self.save_load_type = "load"
        self.status.config(text="Loading game...")
        self.after(100, self.check_save_load)

    # Resets everything to start a fresh new game
    def new_game(self):

        # Prevent conflicting actions while the AI is thinking
        if self.ai_game.worker.future is not None:
            return

        # Return to normal two-player mode
        self.ai_game.ai_mode = False

        # Reset the board
        self.board.reset()

        # Set the turn back to player X
        self.move.current_player = 0

        # Clear the move history
        self.move.move_history = []

        # Allow the game to continue
        self.game_over = False

        # Refresh the board
        self.refresh_board()

        # Update the message
        self.status.config(text="New game! Player X's turn.")

    # Undoes the most recent move
    def undo_move(self):

        # Prevent conflicting actions while the AI is thinking
        if self.ai_game.worker.future is not None:
            return

        # Prevent undo from disrupting AI turn order
        if self.ai_game.ai_mode:
            self.status.config(text="Undo is unavailable in AI mode.")
            return

        if self.move.undo_move(self.board):
            # Update the board to remove the undone piece
            self.refresh_board()

            # Update whose turn it is
            player = self.move.players[self.move.current_player]
            self.status.config(text=f"Player {player}'s turn")
        else:
            self.status.config(text="There are no moves to undo.")

    # Shows the player which column is recommended
    def show_hint(self):

        # Prevent conflicting actions while the AI is thinking
        if self.ai_game.worker.future is not None:
            return

        column = self.move.get_hint_column(self.board)

        if column != None:
            self.status.config(text=f"Suggested move: Column {column + 1}!")
        else:
            self.status.config(text="No available moves!")

    # Closes the game and its connections
    def quit_game(self):

        # Prevent conflicting actions while the AI is thinking
        if self.ai_game.worker.future is not None:
            return

        # Wait for any pending save/load request before closing
        if self.save_load_future is not None:
            return

        if self.client_connected == True:
            self.game_client.close_connection()

        # Stop the server
        self.game_server.close_server()

        # Shut down the background thread pool
        self.executor.shutdown(False)

        # Shut down the AI background worker
        self.ai_game.worker.shutdown()
        self.file_executor.shutdown(False)

        # Close the game window
        self.destroy()

    # Checks when the socket request has finished
    def check_save_load(self):
        if self.save_load_future == None:
            return

        # Check if the background task is finished
        if self.save_load_future.done() == False:
            self.after(100, self.check_save_load)
            return

        try:
            response = self.save_load_future.result()
        except Exception:
            response = None

        operation = self.save_load_type

        self.save_load_future = None
        self.save_load_type = None

        if response == None:
            self.status.config(text="Request failed.")
            return

        if operation == "save":
            if response.get("success") == True:
                self.status.config(text="Game saved successfully.")
            else:
                self.status.config(text="Could not save the game.")
        elif operation == "load":
            if response.get("success") == True:
                saved_data = response

                self.board.board = saved_data["board"]
                self.move.current_player = saved_data["current_player"]

                self.move.move_history = []
                for item in saved_data.get("move_history", []):
                    self.move.move_history.append((item[0], item[1], item[2]))

                self.game_over = False
                self.refresh_board()

                player = self.move.players[self.move.current_player]
                self.status.config(text=f"Game loaded! Player {player}'s turn.")
            else:
                self.status.config(text="Could not load the game.")