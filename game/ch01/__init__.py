"""Chapter 1: Getting Started — 100 Bandit-style levels across 10 stages."""

from game.helpers import LevelSpec
from game.ch01.stage_01 import LEVELS as S01
from game.ch01.stage_02 import LEVELS as S02
from game.ch01.stage_03 import LEVELS as S03
from game.ch01.stage_04 import LEVELS as S04
from game.ch01.stage_05 import LEVELS as S05
from game.ch01.stage_06 import LEVELS as S06
from game.ch01.stage_07 import LEVELS as S07
from game.ch01.stage_08 import LEVELS as S08
from game.ch01.stage_09 import LEVELS as S09
from game.ch01.stage_10 import LEVELS as S10


def load_ch01_levels() -> dict[int, LevelSpec]:
    """Return all 100 Chapter 1 levels indexed by level ID (1..100)."""
    all_specs = [*S01, *S02, *S03, *S04, *S05, *S06, *S07, *S08, *S09, *S10]
    by_id = {spec.id: spec for spec in all_specs}
    if len(by_id) != 100 or set(by_id.keys()) != set(range(1, 101)):
        raise ValueError(f"Expected 100 sequential levels 1..100, got {len(by_id)}")
    return by_id
