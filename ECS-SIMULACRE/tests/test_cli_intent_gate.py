from dataclasses import dataclass

import pytest

from ecs_simulacre.cli import _preflight_intent_gate


@dataclass
class _SettingsStub:
    enforce_intent_translation: bool = True
    intent_uncertainty_threshold: float = 0.65


def test_preflight_intent_gate_blocks_ambiguous() -> None:
    with pytest.raises(ValueError):
        _preflight_intent_gate("Fais un modele.", _SettingsStub())


def test_preflight_intent_gate_passes_specific() -> None:
    _preflight_intent_gate(
        "Construire un simulacre SIR stochastique avec beta et gamma pour infectes/retablis.",
        _SettingsStub(),
    )

