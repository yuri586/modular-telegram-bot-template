from __future__ import annotations

from profiles.base import DemoProfile
from profiles.common_labels import BASE_LABELS
from profiles.photographer.seed import seed
from profiles.photographer.ui import PhotographerUI

profile = DemoProfile(
    slug="photographer",
    seed=seed,
    ui=PhotographerUI(),
    labels=BASE_LABELS,
)