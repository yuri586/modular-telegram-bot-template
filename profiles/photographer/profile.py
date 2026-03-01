from __future__ import annotations

from profiles.base import DemoProfile
from profiles.photographer.seed import seed

profile = DemoProfile(slug="photographer", seed=seed)