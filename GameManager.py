from Card import *
from CardType import *
from BotType import *
from Bot import *
from DeckBuilder import *
from Dealer import *
from InOutHandler import *
from MoveHandler import *

class GameManager:
    MAX_TURNS = 5000
    
    def __init__(self, player_types: list[BotType], verbose: bool = False):
        if len(player_types) < 2:
            raise ValueError("A game needs at least 2 players")

        self.player_types = list(player_types)
        self.dealer = Dealer(DeckBuilder(), len(self.player_types))
        self.player_count = self.dealer.get_player_count()

        if self.player_count != len(self.player_types):
            raise ValueError(f"A game can have at most {self.dealer.max_players} players")

        self.bots = [None if t == BotType.HUMAN else Bot(t) for t in self.player_types]
        self.human_count = self.bots.count(None)
        self.verbose = verbose and self.human_count == 0
        self.logging = self.verbose or self.human_count > 0
        self.in_out_handler = InOutHandler()
        self.placed_cards = []

    def get_name(self, index: int) -> str:
        if self.bots[index] is None:
            return f"Player {index + 1}"

        return f"Player {index + 1} ({self.player_types[index]})"

    def log(self, events: list[str], index: int, text: str):
        if self.verbose:
            print(text)
        elif self.human_count == 1 and self.bots[index] is None:
            return
        else:
            events.append(text)

    def get_human_lines(self, events: list[str], hands: list[list[Card]]) -> list[str]:
        sizes = ", ".join(f"Player {i + 1}: {len(hand)}" for i, hand in enumerate(hands))
        lines = events.copy() + [f"Cards in hand - {sizes}"]
        events.clear()
        return lines

    def choose_card(self, index: int, hands: list[list[Card]], playable_hand: list[Card], previous_card: Card, pickup_needed: bool, move_handler: MoveHandler, events: list[str]) -> Card:
        bot = self.bots[index]

        if bot is None:
            lines = self.get_human_lines(events, hands)
            return self.in_out_handler.get_next_card(hands[index], previous_card, index + 1, pickup_needed, lines)

        next_index = move_handler.get_next_player_index(index, 1)
        return bot.get_next_card(previous_card, playable_hand, len(hands[next_index]))

    def pick_up(self, index: int, hands: list[list[Card]], pickup_count: int, events: list[str]) -> Card:
        hand = hands[index]
        is_human = self.bots[index] is None
        amount = pickup_count if pickup_count != 0 else 1
        hand_size_before = len(hand)

        self.dealer.handle_deck_refill(amount, self.placed_cards)
        self.dealer.pickup_cards(amount, index)

        if is_human:
            self.in_out_handler.show_pickup(hand, amount, index + 1, self.get_human_lines(events, hands))
        elif self.logging:
            self.log(events, index, f"{self.get_name(index)} picked up {amount} card(s)")

        next_card = None
        picked_up_one = pickup_count == 0 and len(hand) > hand_size_before

        if picked_up_one and MoveHandler.is_valid_move(self.placed_cards[-1], hand[-1], False):
            if not is_human or self.in_out_handler.play_from_pickup(hand[-1]):
                next_card = hand[-1]

        if is_human and next_card is None:
            self.in_out_handler.end_turn()

        return next_card

    def choose_colour(self, index: int, hand: list[Card]) -> CardColour:
        bot = self.bots[index]

        if bot is None:
            return self.in_out_handler.get_colour_choice()

        return bot.choose_colour(hand)

    def run_game(self) -> int:
        hands = self.dealer.get_hands()
        self.placed_cards = [self.dealer.get_first_card()]
        placed_cards = self.placed_cards
        move_handler = MoveHandler(hands)

        current_player_index = 0
        pickup_count = 0 
        events = []

        for _ in range(GameManager.MAX_TURNS):
            previous_card = placed_cards[-1]
            hand = hands[current_player_index]
            pickup_needed = pickup_count != 0
            playable_hand = [card for card in hand if MoveHandler.is_valid_move(previous_card, card, pickup_needed)]

            if len(playable_hand) > 0:
                next_card = self.choose_card(current_player_index, hands, playable_hand, previous_card,
                                             pickup_needed, move_handler, events)
            else:
                next_card = self.pick_up(current_player_index, hands, pickup_count, events)
                pickup_count = 0

                if next_card is None:
                    current_player_index = move_handler.get_next_player_index(current_player_index, 1)
                    continue

            hand.remove(next_card)
            placed_cards.append(next_card)

            if len(hand) == 0:
                if self.human_count > 0:
                    self.in_out_handler.print_lines(events)

                return current_player_index + 1

            if next_card.get_type() == CardType.DRAW_TWO:
                pickup_count += 2
            elif next_card.get_type() == CardType.WILD_DRAW_FOUR:
                pickup_count += 4

            player_index = current_player_index
            current_player_index, colour_pick_needed = move_handler.handle_move(player_index, next_card)

            if colour_pick_needed:
                next_card.set_colour(self.choose_colour(player_index, hand))

            if self.logging:
                self.log(events, player_index, f"{self.get_name(player_index)} played {next_card}")

            if self.human_count > 1 and self.bots[player_index] is None:
                self.in_out_handler.end_turn()
        return -1