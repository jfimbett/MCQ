from __future__ import annotations
from dataclasses import dataclass

@dataclass
class ScoreParams:
    base_score: int = 1000
    speed_bonus_max: int = 500
    answer_window_seconds: int = 25

    def compute(self, t_seconds: float) -> int:
        # linear decay: max(0, bonus_max * (1 - t/T))
        bonus = 0
        if self.speed_bonus_max > 0 and self.answer_window_seconds > 0:
            frac = 1 - (t_seconds / self.answer_window_seconds)
            if frac > 0:
                bonus = round(self.speed_bonus_max * frac)
        return self.base_score + max(0, bonus)

# convenience function

def compute_score(base_score: int, speed_bonus_max: int, answer_window_seconds: int, t_seconds: float) -> int:
    return ScoreParams(base_score, speed_bonus_max, answer_window_seconds).compute(t_seconds)
