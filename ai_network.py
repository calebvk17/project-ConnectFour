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