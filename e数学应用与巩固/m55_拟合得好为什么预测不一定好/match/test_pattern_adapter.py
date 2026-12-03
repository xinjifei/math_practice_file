import unittest
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from pattern_adapter import features, causal_dedup
from fit_shapes import load_windows, signals


class PatternTests(unittest.TestCase):
    def test_downward_and_upward_segments_preserve_direction(self):
        up = features([10, 11, 12, 13, 14, 15, 16], 2, 4)
        down = features([16, 15, 14, 13, 12, 11, 10], 2, 4)
        self.assertTrue(all(x > 0 for x in up))
        self.assertTrue(all(x < 0 for x in down))

    def test_later_better_overlapping_signal_cannot_erase_earlier(self):
        candidates = [dict(start=0, end=19, score=5), dict(start=1, end=20, score=1)]
        self.assertEqual(causal_dedup(candidates), [candidates[0]])

    def test_same_day_picks_best_and_nonoverlapping_is_kept(self):
        candidates = [dict(start=0, end=19, score=5), dict(start=2, end=19, score=1), dict(start=20, end=39, score=3)]
        self.assertEqual(causal_dedup(candidates), [candidates[1], candidates[2]])

    def test_train_label_must_mature_by_cutoff(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'stock.csv'
            dates = pd.date_range('2026-01-01', periods=70)
            pd.DataFrame({'date': dates, 'close': np.arange(70) + 100}).to_csv(path, index=False)
            cutoff = dates[45]
            rows = load_windows([path], cutoff)
            by_end = {row['end']: row for row in rows}
            self.assertEqual(by_end[25]['period'], 'train')
            self.assertEqual(by_end[26]['period'], 'gap')
            self.assertEqual(by_end[46]['period'], 'test')

    def test_missing_future_return_does_not_change_signal(self):
        row = dict(stock='a', start=0, end=19, x=(0.1, 0.0, -0.1), ret=float('nan'))
        result = signals([row], np.array(row['x']), np.ones(3), 0.01)
        self.assertEqual(len(result), 1)


if __name__ == '__main__':
    unittest.main()
