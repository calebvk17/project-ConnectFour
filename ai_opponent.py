from win_check import WinChecker

class AIOpponent:
    # copy each row in the original board this allows the AI to make moves without affecting the original board
    def __init__(self, board, piece= "O"):
        self.board = [row.copy() for row in board]
        self.piece = piece
        self.move_stack = [] #empty stack to keep track of moves made by ai

      # Simulate placing a piece in a selected column
    def simulate_move(self, column, piece):

        # Check if the column is outside the board
        if column < 0 or column >= len(self.board[0]):
            return False

        # Search backwards from the bottom row to the top
        # len(self.board) - 1 gives the last row's index
        # The first -1 means stop before reaching index -1
        # The second -1 means decrease the row index by 1 each time
        for row in range(len(self.board) - 1, -1, -1):

            # Check if the current position is empty and place the piece temporarily in the empty pos
            if self.board[row][column] == " ":
                self.board[row][column] = piece

                # Store the row, column and piece together as a tuple
                # append() pushes the move onto the top of the stack
                self.move_stack.append((row, column, piece))

                return True

        return False  # Column is full

    def undo_simulated_move(self):

        # Check if there are any moves to undo
        if len(self.move_stack) == 0:
            return False

        # Pop the most recent move and extract its information
        row, column, piece = self.move_stack.pop()

        # Restore the position to its original empty state
        self.board[row][column] = " "

        return True
        
    def get_valid_columns(self):

        # Return the indexes of columns whose top row is empty
        return [col for col in range(len(self.board[0]))
                if self.board[0][col] == " "]


    def evaluate_board(self):

        # Initialize the win checker using the simulated board
        checker = WinChecker(self.board)

        # If the AI is O, the opponent is X, otherwise the opponent is O
        opponent = "X" if self.piece == "O" else "O"

        # Return a positive score if the AI wins
        if checker.check_win(self.piece):
            return 1000

        # Return a negative score if the opponent wins
        if checker.check_win(opponent):
            return -1000

        # Return a neutral score if neither player has won
        return 0


    def minimax(self, depth, maximizing):

        # Evaluate the current board and find available columns
        score = self.evaluate_board()
        valid_columns = self.get_valid_columns()

        # Base case: stop if a player wins, the board is full or depth reaches zero
        if depth == 0 or score != 0 or not valid_columns:
            return score

        opponent = "X" if self.piece == "O" else "O"

        # Maximizing represents the AI's turn
        if maximizing:

            # Start at negative infinity so any score will be higher
            best_score = float("-inf")

            for column in valid_columns:
                self.simulate_move(column, self.piece)

                # Recursively explore the opponent's turn with one less move remaining
                score = self.minimax(depth - 1, False)

                # Undo the simulated move before testing another column
                self.undo_simulated_move()

                # Keep the highest score found so far
                best_score = max(best_score, score)

            return best_score

        # Minimizing represents the opponent's turn
        else:

            # Start at positive infinity so any score will be lower
            best_score = float("inf")

            for column in valid_columns:
                self.simulate_move(column, opponent)

                # Recursively explore the AI's next turn
                score = self.minimax(depth - 1, True)

                # Restore the board before testing another column
                self.undo_simulated_move()

                # Keep the lowest score found so far
                best_score = min(best_score, score)

            return best_score
        
    def choose_move(self, depth=3):

        best_score = float("-inf") #start at negative infinity so any score will be higher and moves will be better
        best_column = None

        # Test every available column
        for column in self.get_valid_columns():

            self.simulate_move(column, self.piece)

            # Evaluate future moves starting with the opponent's turn
            score = self.minimax(depth - 1, False)

            self.undo_simulated_move()

            # Store the column if it produces a better score
            if score > best_score:
                best_score = score
                best_column = column

        return best_column