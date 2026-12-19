import random
from Card import *
from CardType import *

try:
    from q_table import Q_TABLE
except ImportError:
    Q_TABLE = {}

class PlayStyles:
    DANGER_CARD_COUNT = 2
    WILD_TYPES = [CardType.WILD, CardType.WILD_DRAW_FOUR]
    PLAIN_COLOURS = [CardColour.BLUE, CardColour.GREEN, CardColour.RED, CardColour.YELLOW]
    NUMBER, SPECIAL, WILD = 0, 1, 2
    RL_Q_TABLE = Q_TABLE
    
    rl_epsilon = 0.0
    rl_decision_log = None
    
    @staticmethod
    def random_choice(previous_card: Card, playable_hand: list[Card], _) -> Card:
        return random.choice(playable_hand)
    
    @staticmethod
    def targeted_special_cards(previous_card: Card, playable_hand: list[Card], next_hand_size: int) -> Card:
        if next_hand_size <= PlayStyles.DANGER_CARD_COUNT:
            for card_type in [CardType.DRAW_TWO, CardType.SKIP, CardType.WILD_DRAW_FOUR]:
                attacks = [card for card in playable_hand if card.get_type() == card_type]
                if attacks:
                    return random.choice(attacks)

        return PlayStyles.wild_saver(previous_card, playable_hand, next_hand_size)
    
    @staticmethod
    def wild_saver(previous_card: Card, playable_hand: list[Card], _) -> Card:
        non_wilds = [card for card in playable_hand if card.get_type() not in PlayStyles.WILD_TYPES]
        
        if len(non_wilds) == 0:
            return random.choice(playable_hand)
        
        return random.choice(non_wilds)
    
    @staticmethod
    def rl_kind(card: Card) -> int:
        if card.get_type() in PlayStyles.WILD_TYPES:
            return PlayStyles.WILD

        if card.get_type().value <= 9:
            return PlayStyles.NUMBER

        return PlayStyles.SPECIAL
    
    @staticmethod
    def rl_state(playable_hand: list[Card], next_hand_size: int) -> tuple:
        kinds = {PlayStyles.rl_kind(card) for card in playable_hand}

        if next_hand_size <= 1:
            size_level = 0
        elif next_hand_size == 2:
            size_level = 1
        elif next_hand_size <= 4:
            size_level = 2
        else:
            size_level = 3

        return (PlayStyles.NUMBER in kinds, PlayStyles.SPECIAL in kinds, PlayStyles.WILD in kinds, size_level)
    
    @staticmethod
    def reinforcement_learning(previous_card: Card, playable_hand: list[Card], next_hand_size: int) -> Card:
        state = PlayStyles.rl_state(playable_hand, next_hand_size)
        kinds = sorted({PlayStyles.rl_kind(card) for card in playable_hand})
        values = PlayStyles.RL_Q_TABLE.get(state)

        if values is None or random.random() < PlayStyles.rl_epsilon:
            kind = random.choice(kinds)
        else:
            kind = max(kinds, key=lambda k: (values[k], random.random()))

        if PlayStyles.rl_decision_log is not None:
            PlayStyles.rl_decision_log.append((state, kind))

        return random.choice([card for card in playable_hand if PlayStyles.rl_kind(card) == kind])
    
    @staticmethod
    def pick_colour(hand: list[Card]) -> CardColour:
        counts = {}

        for card in hand:
            colour = card.get_colour()
            if colour != CardColour.WILD:
                counts[colour] = counts.get(colour, 0) + 1

        if not counts:
            return random.choice(PlayStyles.PLAIN_COLOURS)

        return max(counts, key=counts.get)