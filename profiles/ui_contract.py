# profiles/ui_contract.py
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class UITexts:
    # любые строки интерфейса профиля (заголовки, подсказки, тексты)
    titles: Mapping[str, str]
    messages: Mapping[str, str]


@dataclass(frozen=True)
class UIButtons:
    # подписи кнопок (чтобы не жили в core)
    labels: Mapping[str, str]


class ProfileUI(Protocol):
    @property
    def texts(self) -> UITexts: ...

    @property
    def buttons(self) -> UIButtons: ...