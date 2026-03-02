# profiles/psychologist/profile.py
from __future__ import annotations

from profiles.base import DemoProfile
from profiles.psychologist.seed import seed

profile = DemoProfile(slug="psychologist", seed=seed)