import random
import json
from typing import Dict
import os

# Game Rules
TOPSCORE_FILE = "topscore.jason" # will create file to store score
HIGHEST_TARGET = 21
DELEAR_MIN = 17
class Player:
    def __init__(self, name: str, is_dealer: bool = False):
        self.name = name
        self.is_dealer = is_dealer
        self.total = 0
    
    def spin_dice(self) -> int:
        spin = random.randint(1,6) # using random lib och randint func and import random
        self.total += spin
        return spin
    
    def restart(self):
        self.total = 0

class Topscore:
    TOPSCORE_FILE = "topscore.json"
    def __init__(self, filename: str = TOPSCORE_FILE):
        self.filename = filename
        self.scores: Dict[str, int] = {'player': 0, 'dealer': 0, 'no result': 0}
        self.load()

    def load(self):
        if not os.path.exists(self.filename):
            return
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.scores = {
                'player': int(data.get('player', 0)),
                'dealer': int(data.get('dealer', 0)),
                'no result': int(data.get('no result', 0))
            }
        except(json.JSONDecodeError, ValueError, PermissionError) as e: # incase file corrupt or inaccessible, don't crash; reset to defualts.
            print(f'OPS: not able to load topscores ({e}). Resetting topscores.')
            self.scores = {'player': 0, 'dealer': 0, 'no result': 0}

    def save(self):
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.scores, f, indent=2)
        except PermissionError as e:
            print(f'Due to error not able to save topscores: {e}')

    def record_win(self, winner: str):
        if winner == 'player':
            self.scores['player'] += 1
        elif winner == 'dealer':
            self.scores['dealer'] += 1
        else:
            self.scores['no result'] += 1

# main class of this game

class DiceGame: 

    def __init__(self, topscore_file: str = TOPSCORE_FILE):
        self.player = Player("Player")
        self.dealer = Player('Dealer', is_dealer=True)
        self.topscore = Topscore(filename=topscore_file)

    def _ask_choice(self, prompt: str, valid: tuple):
        while True:
            choice = input(prompt).strip().lower()
            if choice in valid:
                return choice
            print(f"Invalid choice: '{choice}'. Valid choices: {', '.join(valid)}")


# Test dealer logic

    def dealer_turn(self) -> str:
        print("n\n--- Dealer's turn ---")
        while self.dealer.total < DELEAR_MIN:
            spin = self.dealer.spin_dice()
            print(f"Dealer Spinned {spin}. Dealer total: {self.dealer.total}")
            if self.dealer.total > HIGHEST_TARGET:
                print("Dealer spoiled!")
                return "spoil"
        print(f"Dealer stand at {self.dealer.total}")
        return "stand"
    
    # New Round of game
    def game_round(self):
        # Total reset and player and deal play turn by turn 
        self.player.restart()
        self.dealer.restart()
        print("\n --- New Game round")
        while True:
            print(f"You Total: {self.player.total}")
            choice = self._ask_choice("Do you want to 'spin' or 'stand'? ", ("spin", "stand"))

            if choice == "spin":
                spin = self.player.spin_dice()
                print(f"You spinned {spin}. Total: {self.player.total}")
                if self.player.total > HIGHEST_TARGET:
                    print("You Spoiled and dealer Wins!")
                    self.topscore.record_win("dealer")
                    return # here round will be over
            else: # if chose stand
                print(f"You stand at {self.player.total}")
                break 
            # Now dealer's turn
        dealer_result = self.dealer_turn()
        if dealer_result == "spoil": # in this case player will win
            print("You win and Dealer Spoiled!")
            self.topscore.record_win("player")
            return
        
        # now needs to compare total of player and dealer
        print(f"\nFinal total - You: {self.player.total}, Dealer: {self.dealer.total}")
        if self.player.total > self.dealer.total:
            print("You Win!")
            self.topscore.record_win("player")
        elif self.dealer.total > self.player.total:
            print("Dealer Win!")
            self.topscore.record_win("dealer")
        else:
            print("It's a Tie!")
            self.topscore.record_win("no result")


    # Display of Topscore
    def show_topscore(self):
        print("\n--- Topscore ---")
        print(f"Player wins: {self.topscore.scores['player']}")
        print(f"Dealer wins: {self.topscore.scores['dealer']}")
        print(f"Ties       : {self.topscore.scores['no result']}")

    # Will run the loop until player stop playing or say no to play

    def run(self):
        print("You are welcome to the BlackJack Dice Game! (Spin 1-6 and be close to 21 without going over)")
        try:
            while True:
                self.game_round()
                self.show_topscore()
                choice = self._ask_choice("\nWana play more? (ja/nej): ", ("ja", "nej"))
                if choice != "ja": # save topscores when exit and break
                    self.topscore.save()
                    print("Thank you for playing and Topscores are saved")
                    break
        except KeyboardInterrupt: # when want to exit by using key board Ctrl + C and save score
            print("\nInterrrupted. Save topscores")
            print("Bye")



if __name__ == "__main__":
    DiceGame().run()