from BotType import BotType
from GameManager import GameManager
from PlayStyles import PlayStyles
from Simulator import Simulator
from Trainer import Trainer

BOT_TYPES = [bot_type for bot_type in BotType if bot_type != BotType.HUMAN]

def ask_int(prompt: str, low: int, high: int, default: int = None) -> int:
    suffix = f" [{low}-{high}]" + (f", Enter for {default:,}" if default is not None else "")

    while True:
        text = input(f"{prompt}{suffix}: ").strip().replace(",", "")

        if text == "" and default is not None:
            return default

        if text.isdigit() and low <= int(text) <= high:
            return int(text)

        print("Invalid input")

def ask_yes_no(prompt: str, default: bool) -> bool:
    while True:
        text = input(f"{prompt} ({'Y/n' if default else 'y/N'}): ").strip().lower()

        if text == "":
            return default

        if text in ("y", "n"):
            return text == "y"

        print("Invalid input")

def ask_bot_type(prompt: str) -> BotType:
    print(prompt)

    for number, bot_type in enumerate(BOT_TYPES, start=1):
        print(f"  {number}: {bot_type}")

    return BOT_TYPES[ask_int("Choose", 1, len(BOT_TYPES)) - 1]

def ask_bot_types(count: int) -> list[BotType]:
    if count > 1 and ask_yes_no("Use the same type for every bot?", True):
        return [ask_bot_type("Bot type:")] * count

    return [ask_bot_type(f"Bot {number} type:") for number in range(1, count + 1)]

def warn_if_untrained(bots: list[BotType]):
    if BotType.REINFORCEMENT_LEARNING in bots and len(PlayStyles.RL_Q_TABLE) == 0:
        print("\nNote: the reinforcement learning bot has not been trained yet, so it plays randomly.")
        print("Choose 'Train the ML bot' in the menu first.")

def play_against_ml_bot():
    bot_count = ask_int("How many ML bots do you want to play against?", 1, 9, 3)
    bots = [BotType.REINFORCEMENT_LEARNING] * bot_count
    warn_if_untrained(bots)
    print("\nYou are Player 1 and you play first.")
    input("Press enter to start: ")

    winner = GameManager([BotType.HUMAN] + bots).run_game()

    if winner == 1:
        print("You win!")
    elif winner == -1:
        print("The game was abandoned")
    else:
        print(f"Player {winner} ({bots[winner - 2]}) wins")

def train_ml_bot():
    opponent_count = 3
    opponents = [BotType.RANDOM_CHOICE] * opponent_count
    games = ask_int("How many training games?", 1000, 500_000, Trainer.DEFAULT_GAMES)

    print(f"\nTraining for {games:,} games...")
    trainer = Trainer(opponents)
    trainer.train(games, max(1, games // 5))
    trainer.save()
    print(f"Saved {len(trainer.q_table)} states to q_table.py. The bot uses the new table straight away.")
    trainer.test()

def run_simulation():
    player_count = ask_int("How many players?", 2, 10, 4)
    bots = ask_bot_types(player_count)
    games = ask_int("How many games?", 1, 500_000, Simulator.DEFAULT_GAMES)
    warn_if_untrained(bots)

    print(f"\nPlaying {games:,} games...")
    simulator = Simulator(bots, True)
    simulator.run(games, max(1, games // 5))
    simulator.print_results()

def main():
    options = {
        "1": ("Play against the ML bot", play_against_ml_bot),
        "2": ("Train the ML bot against random bots", train_ml_bot),
        "3": ("Run a simulation", run_simulation),
    }

    while True:
        print("\nUNO")

        for key, (label, _) in options.items():
            print(f"  {key}: {label}")

        print("  4: Quit")
        choice = input("Choose: ").strip()

        if choice == "4":
            return

        if choice in options:
            options[choice][1]()
        else:
            print("Invalid input")

if __name__ == "__main__":
    main()