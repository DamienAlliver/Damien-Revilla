import random

class GameSession:
    def __init__(self, level, num_cards, mode="Classic"):
        self.level = level
        self.num_cards = num_cards
        self.mode = mode
        self.state = "idle" # idle, playing, over
        
        # We need num_cards / 2 pairs. 
        # For simplicity, card types will just be integers from 0 to (num_cards/2) - 1
        num_pairs = self.num_cards // 2
        card_types = list(range(num_pairs)) * 2
        random.shuffle(card_types)
        
        # Board state: stores type for each index
        self.board = card_types
        # Flipped state: True if face up, False if face down
        self.flipped = [False] * self.num_cards
        # Matched state: True if permanently matched
        self.matched = [False] * self.num_cards
        
        # Currently selected indices
        self.selected = []
        
        self.matches_found = 0
        self.total_pairs = num_pairs
        self.clicks = 0

    def can_flip(self, index):
        if self.state != "playing": return False
        if len(self.selected) >= 2: return False
        if self.flipped[index] or self.matched[index]: return False
        return True

    def flip_card(self, index):
        if not self.can_flip(index):
            return False
            
        self.flipped[index] = True
        self.selected.append(index)
        self.clicks += 1
        return True

    def check_match(self):
        """Returns True if match, False if mismatch, None if < 2 selected."""
        if len(self.selected) < 2:
            return None
            
        idx1, idx2 = self.selected[0], self.selected[1]
        is_match = (self.board[idx1] == self.board[idx2])
        
        if is_match:
            self.matched[idx1] = True
            self.matched[idx2] = True
            self.matches_found += 1
        else:
            self.flipped[idx1] = False
            self.flipped[idx2] = False
            
        self.selected = []
        
        if self.matches_found == self.total_pairs:
            self.state = "over"
            
        return is_match

    def is_game_over(self):
        return self.state == "over"
