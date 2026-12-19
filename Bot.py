from Card import *
from BotType import *
from PlayStyles import *

class Bot:
    METHODS = {
        BotType.RANDOM_CHOICE: PlayStyles.random_choice,
        BotType.TARGETED_SPECIAL_CARDS: PlayStyles.targeted_special_cards,
        BotType.WILD_SAVER: PlayStyles.wild_saver,
        BotType.REINFORCEMENT_LEARNING: PlayStyles.reinforcement_learning
    }
    
    def __init__(self, type: BotType):
        if type not in Bot.METHODS:
            raise ValueError("Invalid bot type")
        
        self.type = type
    
    def get_next_card(self, previous_card: Card, playable_hand: list[Card], next_hand_size: int) -> Card:
        return Bot.METHODS[self.type](previous_card, playable_hand, next_hand_size)
    
    def choose_colour(self, hand: list[Card]) -> CardColour:
        return PlayStyles.pick_colour(hand)