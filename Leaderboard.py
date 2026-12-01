import csv
import tkinter as tk

def merge(left: list, right: list):
    """Join two sorted lists into one sorted list (most wins first)."""
    result: list = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if left[i][1] >= right[j][1]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # One list ran out, so add whatever is left of the other
    return result + left[i:] + right[j:]

def stats_sort(stats: list):
    """Merge sort (divide and conquer): split in half, sort each half, merge."""

    if len(stats) <= 1:
        return stats

    middle = len(stats) // 2
    left = stats_sort(stats[:middle])
    right = stats_sort(stats[middle:])

    return merge(left, right)

class Leaderboard:
    def __init__(self, filename):
        self.stats: dict[str, dict[str, int]] = {}
        self.filename: str = filename
        self.recent: list[str] = []  # stack of recent results, newest at the end

    def add_player(self, name):
        """Add the player with all counts at 0, if not already there."""
        if name not in self.stats:
            self.stats[name] = {"wins": 0, "losses": 0, "draws": 0}

    def record_result(self, winner, loser):
        """winner +1 win, loser +1 loss. Decide how you'll record a draw."""
        self.add_player(winner)
        self.add_player(loser) 

        self.stats[winner]["wins"] += 1
        self.stats[loser]["losses"] += 1
        self.recent.append(f"{winner} beat {loser}")  # push

    def record_draw(self, player1, player2):
        """Both players +1 draw."""
        self.add_player(player1)
        self.add_player(player2)
        self.stats[player1]["draws"] += 1
        self.stats[player2]["draws"] += 1
        self.recent.append(f"{player1} drew with {player2}")  # push

    def get_sorted(self):
        """Turn self.stats into a list and return it sorted by wins,
        using your recursive sort."""
        player_stats_list: list = []
        for player, stats in self.stats.items():
            player_stats_list.append((player, stats["wins"], stats["losses"], stats["draws"]))
        return stats_sort(player_stats_list)

    def save(self):
        """Write every player to self.filename as CSV."""
        with open(self.filename, "w", newline="") as f:
            writer = csv.writer(f)
            for player, stats in self.stats.items():
                writer.writerow([player, stats["wins"], stats["losses"], stats["draws"]])

    def load(self):
        """Read self.filename into self.stats. If the file doesn't exist
        yet, start with an empty dict (don't crash)."""
        try:
            with open(self.filename, "r") as f:
                reader = csv.reader(f)
                for row in reader:
                    player, wins, losses, draws = row
                    self.stats[player] = {"wins": int(wins), "losses": int(losses), "draws": int(draws)}
        except FileNotFoundError:
            pass

    def leaderboardGUI(self):
        '''Uses tkinter to make a GUI for the leaderboard.'''
        window = tk.Tk()
        window.title("Leaderboard")
        window.geometry("400x400")

        title = tk.Label(window, text="Leaderboard", font=("Arial", 16))
        title.pack(pady=10)

        sorted_stats = self.get_sorted()

        if len(sorted_stats) == 0:
            no_stats_label = tk.Label(window, text="No stats available.", font=("Arial", 12))
            no_stats_label.pack(pady=10)

        for rank, stat in enumerate(sorted_stats, 1):
            text = f"{rank}. {stat[0]} - {stat[1]}W {stat[2]}L {stat[3]}D"
            tk.Label(window, text=text).pack()

        tk.Label(window, text="Recent games", font=("Arial", 12)).pack(pady=(15, 0))

        stack = self.recent.copy()
        shown = 0

        while len(stack) > 0 and shown < 3:
            tk.Label(window, text=stack.pop()).pack()  # pop gives the newest first
            shown += 1

        tk.Button(window, text="Close", command=window.destroy).pack(pady=10)
        window.mainloop()


#testing
'''
lb = Leaderboard("test.csv")
lb.record_result("Alice", "Bob")
lb.record_result("Alice", "Carl")
lb.record_result("Carl", "Bob")
lb.leaderboardGUI()
'''