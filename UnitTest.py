"""
Unit tests for blackjack_dice.py

Rationale (why these tests):
1) test_roll_range: Ensure dice roll is within 1..6. This checks the fundamental random generation contract.
2) test_bust_detection: Make sure a player can bust when rolls push total > 21 (using deterministic patch).
3) test_dealer_hits_until_17: Validate dealer logic — dealer must keep rolling until >= 17 (deterministic).
4) test_highscore_persistence: Ensure highscores are saved and reloaded correctly (file persistence).

We mock random.randint to make behavior deterministic for tests that depend on rolls.
"""

import os
import tempfile
import unittest
from unittest.mock import patch
from DiceGame import Player, Topscore, DiceGame

class TestBlackjackDice(unittest.TestCase):

    def test_spin_range(self):
        
        p = Player("Tester")
        for _ in range(100):
            r = p.spin_dice()
            # Even though total grows, we're only validating the last roll value.
            self.assertTrue(1 <= r <= 6, f"spin out of range: {r}")

    def test_bust_detection(self):
        
        p = Player("Tester")
        p.total = 20
        with patch("DiceGame.random.randint", return_value=2):
            r = p.spin_dice()
            self.assertEqual(r, 2)
            self.assertTrue(p.total > 21, f"Expected spoil, total={p.total}")

    def test_dealer_hits_until_17(self):
       
        game = DiceGame(topscore_file=":memory:")  # use dummy filename; we won't persist here
        # ensure dealer starts at 0
        game.dealer.restart()
        seq = [5, 5, 6, 1]
        with patch("DiceGame.random.randint", side_effect=seq):
            result = game.dealer_turn()
            self.assertEqual(result, "stand")
            self.assertGreaterEqual(game.dealer.total, 17)
            self.assertEqual(game.dealer.total, sum(seq))  # sum(seq) == 17

    def test_highscore_persistence(self):
        
        tmp = tempfile.NamedTemporaryFile(delete=False)
        tmpname = tmp.name
        tmp.close()
        try:
            # create highscore, modify, save
            hs1 = Topscore(filename=tmpname)
            hs1.scores = {"player": 0, "dealer": 0, "no result": 0}
            hs1.record_win("player")
            hs1.record_win("dealer")
            hs1.record_win("no result")
            hs1.save()

            # load again and check
            hs2 = Topscore(filename=tmpname)
            self.assertEqual(hs2.scores["player"], 1)
            self.assertEqual(hs2.scores["dealer"], 1)
            self.assertEqual(hs2.scores["no result"], 1)
        finally:
            try:
                os.remove(tmpname)
            except OSError:
                pass

if __name__ == "__main__":
    unittest.main()