"""Conformer and species model tests."""

from typing import Any

import numpy as np
import pytest
from pydantic import ValidationError

from ktdata import Conformer, ElectronicLevel, Species


def make_conformer(n: int = 2, **overrides: Any) -> Conformer:  # noqa: ANN401
    """Generate a dummy conformer of a certain number of atoms."""
    level = ElectronicLevel(energy=0.0, degeneracy=2)
    defaults = Conformer(
        symbols=["H"] * n,
        coordinates=np.random.default_rng().random((n, 3)),
        electronic_levels=[level],
        zero_energy=-123.456789,
    ).model_dump()
    return Conformer(**(defaults | overrides))


def test_species_builds_from_plain_lists() -> None:
    """A species builds from plain lists and nested models (a starter to live-test)."""
    species = Species(name="CH4", conformers=[make_conformer()])
    print(species)  # noqa: T201


def test_conformer_rejects_too_many_frequencies() -> None:
    """Conformer rejects too many frequencies."""
    with pytest.raises(ValidationError):
        make_conformer(n=2, frequencies=[1000.0, 200.0])


def test_conformer_rejects_non_zero_ground_level() -> None:
    """Conformer rejects unsorted electronic levels."""
    electronic_levels = [
        ElectronicLevel(energy=0.1, degeneracy=1),
    ]
    with pytest.raises(ValidationError):
        make_conformer(electronic_levels=[electronic_levels])


def test_conformer_rejects_unsorted_electronic_levels() -> None:
    """Conformer rejects unsorted electronic levels."""
    electronic_levels = [
        ElectronicLevel(energy=0.5, degeneracy=1),
        ElectronicLevel(energy=0.0, degeneracy=2),
    ]
    with pytest.raises(ValidationError):
        make_conformer(electronic_levels=[electronic_levels])
