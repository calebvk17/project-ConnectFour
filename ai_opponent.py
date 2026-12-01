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



