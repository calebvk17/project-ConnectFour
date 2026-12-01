import argparse
import socket
import threading
import time

from game_board import Board, Move
from win_check import WinChecker
from Leaderboard import Leaderboard


class MultiplayerServer:
    def __init__(self, leaderboard, host="127.0.0.1", port=5050):
        self.leaderboard = leaderboard
        self.host = host
        self.port = port

        self.board = Board()
        self.move = Move()
        self.checker = WinChecker(self.board.board)

        self.players = []
        self.names = []

        self.gameOver = False
        self.lock = threading.Lock()

    def start(self):
        """Wait for two players, then run the game until it ends."""
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((self.host, self.port))
        server.listen()
        server.settimeout(0.5)

        print(f"Server running on {self.host}:{self.port}. Waiting for two players...")

        try:
            while len(self.players) < 2:
                try:
                    connection, address = server.accept()
                except socket.timeout:
                    continue

                name = connection.recv(1024).decode().strip()

                if name == "":
                    connection.close()
                    continue

                if name in self.names:
                    name = name + "2"

                symbol = self.move.players[len(self.players)]
                connection.sendall(f"Welcome {name}! You are {symbol}.\n".encode())

                self.players.append(connection)
                self.names.append(name)
                print(f"{name} connected as {symbol}.")

            boardText = self.board_text()
            self.send(0, boardText + "YOUR TURN\n")
            self.send(1, boardText + f"Waiting for {self.names[0]} to move...\n")

            threads = []

            for index in range(2):
                thread = threading.Thread(
                    target=self.handle_player,
                    args=(index,),
                    daemon=True
                )
                thread.start()
                threads.append(thread)

            while threads[0].is_alive() or threads[1].is_alive():
                time.sleep(0.5)

        except KeyboardInterrupt:
            print("\nShutting down.")

        finally:
            for connection in self.players:
                connection.close()

            server.close()
            print("Server closed.")

    def handle_player(self, index):
        """Read one player's moves in its own thread until the game is over."""
        connection = self.players[index]

        while True:
            try:
                data = connection.recv(1024)
            except OSError:
                data = b""

            if not data:
                self.player_left(index)
                break

            with self.lock:
                if self.gameOver:
                    break

                self.handle_move(index, data.decode().strip())

                if self.gameOver:
                    break

    def handle_move(self, index, text):
        """Check one move, place the piece, and send the result to both players."""
        if self.move.current_player != index:
            self.send(index, "It is not your turn.\n")
            return

        if text not in ["1", "2", "3", "4", "5", "6", "7"]:
            self.send(index, "Enter a column from 1 to 7.\nYOUR TURN\n")
            return

        column = int(text) - 1

        if not self.move.is_valid_move(self.board, column):
            self.send(index, "That column is full.\nYOUR TURN\n")
            return

        self.move.make_move(self.board, column)
        piece = self.move.players[index]
        boardText = self.board_text()
        other = 1 - index

        if self.checker.check_win(piece):
            self.gameOver = True
            self.send(index, boardText + "You win!\nGAME OVER\n")
            self.send(other, boardText + f"{self.names[index]} wins.\nGAME OVER\n")
            self.leaderboard.record_result(self.names[index], self.names[other])
            self.leaderboard.save()

        elif self.checker.check_draw():
            self.gameOver = True
            self.send(index, boardText + "It's a draw!\nGAME OVER\n")
            self.send(other, boardText + "It's a draw!\nGAME OVER\n")
            self.leaderboard.record_draw(self.names[0], self.names[1])
            self.leaderboard.save()

        else:
            self.move.switch_player()
            self.send(index, boardText + f"Waiting for {self.names[other]} to move...\n")
            self.send(other, boardText + "YOUR TURN\n")

    def player_left(self, index):
        """End the game if a player disconnects and give the other player the win."""
        with self.lock:
            if self.gameOver:
                return

            self.gameOver = True
            other = 1 - index

            self.send(other, "Your opponent left. You win!\nGAME OVER\n")

            if len(self.move.move_history) > 0:
                self.leaderboard.record_result(self.names[other], self.names[index])
                self.leaderboard.save()

    def send(self, index, text):
        """Send text to one player, ignoring errors if they already left."""
        try:
            self.players[index].sendall(text.encode())
        except OSError:
            pass

    def board_text(self):
        """Return the board as text made of X and O."""
        text = "\n  1 2 3 4 5 6 7\n"

        for row in self.board.board:
            text += "| " + " ".join(row) + " |\n"

        return text


def main():
    """Read the command-line options and start the server."""
    parser = argparse.ArgumentParser(description="Two-player Connect Four server")
    parser.add_argument("--host", default="127.0.0.1", help="address to listen on")
    parser.add_argument("--port", type=int, default=5050, help="port to listen on")
    parser.add_argument("--stats-file", dest="statsFile", default="leaderboard.csv",
                        help="CSV file where the leaderboard is saved")
    args = parser.parse_args()

    leaderboard = Leaderboard(args.statsFile)
    leaderboard.load()

    server = MultiplayerServer(leaderboard, args.host, args.port)
    server.start()


if __name__ == "__main__":
    main()
