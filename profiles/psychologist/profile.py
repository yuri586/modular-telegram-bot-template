from __future__ import annotations

from profiles.base import DemoProfile
from profiles.common_labels import BASE_LABELS
from profiles.psychologist.seed import seed
from profiles.psychologist.ui import PsychologistUI

profile = DemoProfile(
    slug="psychologist",
    seed=seed,
    ui=PsychologistUI(),
    labels=BASE_LABELS,
)