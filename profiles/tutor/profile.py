# profiles/tutor/profile.py
from __future__ import annotations

from profiles.base import DemoProfile
from profiles.tutor.seed import seed

profile = DemoProfile(slug="tutor", seed=seed)