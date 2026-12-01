import argparse
import socket


def play_online(host, port):
    """Connect to the server and play one game in the terminal."""
    name = input("Enter your name: ").strip()

    if name == "":
        name = "Player"

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client.connect((host, port))
    except OSError:
        print("Could not connect to the server. Is it running?")
        client.close()
        return

    try:
        client.sendall(name.encode())

        while True:
            data = client.recv(1024)

            if not data:
                print("\nLost connection to the server.")
                break

            text = data.decode()
            print(text)

            if "GAME OVER" in text:
                break

            if "YOUR TURN" in text:
                choice = input("Choose a column (1-7): ").strip()

                while choice == "":
                    choice = input("Please enter a column (1-7): ").strip()

                client.sendall(choice.encode())

    except OSError:
        print("\nLost connection to the server.")

    client.close()


def main():
    """Read the command-line options and join the game."""
    parser = argparse.ArgumentParser(description="Two-player Connect Four client")
    parser.add_argument("--host", default="127.0.0.1", help="server address")
    parser.add_argument("--port", type=int, default=5050, help="server port")
    args = parser.parse_args()

    play_online(args.host, args.port)


if __name__ == "__main__":
    main()
