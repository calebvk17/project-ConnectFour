from concurrent.futures import ThreadPoolExecutor
from ai_opponent import AIOpponent


def request_ai_move(client, board, piece="O"):

    # Send the board and AI symbol through the existing socket connection
    response = client.send_message({
        "type": "ai_move",
        "board": board,
        "piece": piece
    })

    # Extract the selected column from a successful server response
    if response is not None and response.get("success"):
        return response.get("column")

    return None


def handle_ai_request(message):

    board = message.get("board")
    piece = message.get("piece", "O")

    # Check that the board contains six rows
    if not isinstance(board, list) or len(board) != 6:
        return {"success": False, "message": "Invalid board."}

    for row in board:

        # Check that each row contains seven columns
        if not isinstance(row, list) or len(row) != 7:
            return {"success": False, "message": "Invalid row."}

        # Ensure every position contains a valid symbol
        if any(cell not in ("X", "O", " ") for cell in row):
            return {"success": False, "message": "Invalid piece."}

    if piece not in ("X", "O"):
        return {"success": False, "message": "Invalid AI symbol."}

    # Create an AI instance using the received board
    ai = AIOpponent(board, piece)

    column = ai.choose_move()

    # Return the selected column to the client
    return {
        "success": column is not None,
        "column": column
    }

class AIWorker:

    def __init__(self):
        # Create a thread pool that can execute one task at a time
        self.executor = ThreadPoolExecutor(max_workers=1)

        # Stores the background task and its eventual result
        self.future = None

    def start_request(self, client, board, piece="O"):

        # Prevent starting another request before collecting the previous result
        if self.future is not None:
            return False

        # Copy the board so changes to the original board do not affect the task
        board_copy = [row.copy() for row in board]

        # Execute request_ai_move in a background thread
        # submit() returns a Future object representing the task
        self.future = self.executor.submit(
            request_ai_move, client, board_copy, piece
        )

        # Indicate that the task was successfully submitted
        return True

    def is_ready(self):

        # Check if a task exists and has finished executing
        return self.future is not None and self.future.done()

    def get_result(self):

        # Do not retrieve the result if the task is still running
        if not self.is_ready():
            return None

        try:
            # Retrieve the column returned by request_ai_move
            return self.future.result()

        finally:
            # Clear the previous task so another request can be started
            self.future = None

    def shutdown(self):

        # Shut down the thread pool without waiting for active tasks to finish
        self.executor.shutdown(wait=False)