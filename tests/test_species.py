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


@pytest.mark.parametrize("name", ["C H3", "CH3!", "#CH3", "CH3'", ""])
def test_species_name_rejects_whitespace_comment_markers_and_quotes(name: str) -> None:
    """Species rejects a name with whitespace, a comment marker or a quote."""
    with pytest.raises(ValidationError):
        Species(name=name, conformers=[make_conformer()])


def test_species_name_accepts_a_leading_digit() -> None:
    """Species accepts a name starting with a digit, as MESS does."""
    Species(name="1CH3", conformers=[make_conformer()])


def test_species_ground_energy_is_lowest_conformer_energy() -> None:
    """Species' ground energy is its lowest conformer energy, wherever it is listed."""
    conformers = [make_conformer(zero_energy=-1.0), make_conformer(zero_energy=-2.0)]
    species = Species(name="X", conformers=conformers)
    assert species.ground_energy == -2.0


@pytest.mark.parametrize(("n", "frequencies"), [(1, []), (2, [1000.0])])
def test_conformer_accepts_3n_minus_5_frequencies(n: int, frequencies: list) -> None:
    """Conformer accepts 3N - 5 frequencies for an atom (none) and a diatomic (one)."""
    make_conformer(n=n, frequencies=frequencies)


def test_conformer_rejects_too_many_frequencies() -> None:
    """Conformer rejects too many frequencies."""
    with pytest.raises(ValidationError):
        make_conformer(n=2, frequencies=[1000.0, 2000.0])


def test_conformer_rejects_non_zero_ground_level() -> None:
    """Conformer rejects electronic levels whose first is not at 0."""
    electronic_levels = [
        ElectronicLevel(energy=0.1, degeneracy=1),
    ]
    with pytest.raises(ValidationError):
        make_conformer(electronic_levels=electronic_levels)


def test_conformer_rejects_unsorted_electronic_levels() -> None:
    """Conformer rejects unsorted electronic levels."""
    electronic_levels = [
        ElectronicLevel(energy=0.0, degeneracy=2),
        ElectronicLevel(energy=0.5, degeneracy=1),
        ElectronicLevel(energy=0.2, degeneracy=1),
    ]
    with pytest.raises(ValidationError):
        make_conformer(electronic_levels=electronic_levels)
