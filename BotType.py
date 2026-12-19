from enum import Enum

class BotType(Enum):
    RANDOM_CHOICE = 0,
    TARGETED_SPECIAL_CARDS = 1,
    WILD_SAVER = 2,
    REINFORCEMENT_LEARNING = 3,
    HUMAN = 4

    def __str__(self) -> str:
        return self.name.replace("_", " ").title()