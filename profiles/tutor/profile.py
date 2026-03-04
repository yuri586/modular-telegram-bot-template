from __future__ import annotations

from profiles.base import DemoProfile
from profiles.tutor.seed import seed
from profiles.tutor.ui import TutorUI

profile = DemoProfile(
    slug="tutor",
    seed=seed,
    ui=TutorUI(),
)