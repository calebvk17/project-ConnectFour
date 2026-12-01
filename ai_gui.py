from ai_network import AIWorker
from win_check import WinChecker


class AIGameController:

    def __init__(self, gui):

        # Store a reference to the existing GUI object
        # This allows us to access its board, methods and buttons
        self.gui = gui

        # AI mode is disabled by default
        self.ai_mode = False

        # Create a worker to handle AI requests in the background
        self.worker = AIWorker()

    def start_ai_game(self):

        # Prevent restarting the game while an AI request is active
        if self.worker.future is not None:
            return

        # Ensure the server is connected before starting AI mode
        if not self.gui.client_connected:
            self.gui.status.config(text="Not connected to server.")
            return

        # Call the existing GUI method to reset the board
        self.gui.new_game()

        # Enable AI mode instead of normal two-player mode
        self.ai_mode = True

        # Update the message displayed at the top of the GUI
        self.gui.status.config(text="AI Mode: Your turn (X)")

    def check_game_over(self, piece):

        # Create a WinChecker using the current board
        checker = WinChecker(self.gui.board.board)

        # Check whether the player has won
        if checker.check_win(piece):

            # Record the player's win
            checker.update_stats(piece)

            self.gui.game_over = True
            self.gui.status.config(text=f"Player {piece} wins!")

        # Check whether the game ended in a draw
        elif checker.check_draw():

            # Record the draw
            checker.update_stats("draws")

            self.gui.game_over = True
            self.gui.status.config(text="Game ended in a draw!")

        # Continue if there is no win or draw
        else:
            return False

        # Refresh the board and disable further moves
        self.gui.refresh_board()

        return True

    def play_move(self, column):

        # Prevent moves if the game has ended or the AI is thinking
        if self.gui.game_over or self.worker.future is not None:
            return

        # Check whether the selected column is available
        if not self.gui.move.is_valid_move(self.gui.board, column):
            return

        # Place the human player's piece
        self.gui.move.make_move(self.gui.board, column)

        # Update the graphical board
        self.gui.refresh_board()

        # Check whether the human has won or drawn
        if self.check_game_over("X"):
            return

        # Switch from the human to the AI
        self.gui.move.switch_player()

        # Inform the player that the AI is calculating its move
        self.gui.status.config(text="AI is thinking...")

        # Disable column buttons during the AI's turn
        for button in self.gui.column_buttons:
            button.config(state="disabled")

        # Request an AI move using the background worker
        self.worker.start_request(
            self.gui.game_client, self.gui.board.board, "O"
        )

        # Schedule a check for the AI's response
        self.gui.after(50, self.poll_ai)

    def poll_ai(self):

        # Check whether the background AI request has finished
        if not self.worker.is_ready():

            # Check again in 50 milliseconds without freezing the GUI
            self.gui.after(50, self.poll_ai)
            return

        # Retrieve the column selected by the AI
        try:
            column = self.worker.get_result()
        except Exception:
            column = None

        # Handle a failed request or an invalid column
        if (type(column) is not int
                or not 0 <= column < 7
                or not self.gui.move.is_valid_move(self.gui.board, column)):

            self.gui.game_over = True
            self.gui.status.config(text="AI request failed. Start a new game.")
            self.gui.refresh_board()
            return

        # Place the AI's piece on the board
        self.gui.move.make_move(self.gui.board, column)

        # Update the graphical board
        self.gui.refresh_board()

        # Check whether the AI has won or drawn
        if self.check_game_over("O"):
            return

        # Switch control back to the human player
        self.gui.move.switch_player()

        # Inform the human that it is their turn
        self.gui.status.config(text="AI Mode: Your turn (X)")