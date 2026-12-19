import argparse
import math
from BotType import BotType
from GameManager import GameManager

class Simulator:
    DEFAULT_BOTS = [BotType.REINFORCEMENT_LEARNING, BotType.RANDOM_CHOICE, BotType.RANDOM_CHOICE, BotType.RANDOM_CHOICE]
    DEFAULT_GAMES = 5000

    def __init__(self, bot_types: list[BotType], rotate_seats: bool = True):
        if BotType.HUMAN in bot_types:
            raise ValueError("A simulation runs without humans")

        self.bot_types = list(bot_types)
        self.rotate_seats = rotate_seats
        self.wins = [0] * len(self.bot_types)
        self.abandoned = 0

    def run(self, games: int, report_every: int = 0):
        count = len(self.bot_types)

        for game_number in range(games):
            shift = game_number % count if self.rotate_seats else 0
            seats = self.bot_types[shift:] + self.bot_types[:shift]
            winner = GameManager(seats).run_game()

            if winner == -1:
                self.abandoned += 1
            else:
                self.wins[(winner - 1 + shift) % count] += 1

            if report_every and (game_number + 1) % report_every == 0:
                print(f"  {game_number + 1}/{games} games played")

    def print_results(self):
        completed = sum(self.wins)
        print(f"\n{completed} games completed" + (f", {self.abandoned} abandoned" if self.abandoned else ""))
        print(f"{'Bot':<4}{'Type':<26}{'Wins':>7}   Win rate (95% margin)")

        for slot, (bot_type, wins) in enumerate(zip(self.bot_types, self.wins), start=1):
            rate = wins / completed if completed else 0
            margin = 1.96 * math.sqrt(rate * (1 - rate) / completed) if completed else 0
            print(f"{slot:<4}{str(bot_type):<26}{wins:>7}   {rate:.1%} +/- {margin:.1%}")

        print(f"Chance level with {len(self.bot_types)} players is {1 / len(self.bot_types):.1%}")

    @staticmethod
    def parse_bot_type(name: str) -> BotType:
        try:
            return BotType[name.upper()]
        except KeyError:
            valid = ", ".join(t.name for t in BotType if t != BotType.HUMAN)
            raise argparse.ArgumentTypeError(f"unknown bot '{name}'. Choose from: {valid}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Simulate games between bots")
    parser.add_argument("--games", type=int, default=Simulator.DEFAULT_GAMES)
    parser.add_argument("--bots", type=Simulator.parse_bot_type, nargs="+", default=Simulator.DEFAULT_BOTS)
    parser.add_argument("--no-rotate", action="store_true", help="do not rotate the seats between games")
    args = parser.parse_args()

    print(f"Playing {args.games} games: " + ", ".join(str(bot) for bot in args.bots))
    simulator = Simulator(args.bots, not args.no_rotate)
    simulator.run(args.games, max(1, args.games // 5))
    simulator.print_results()