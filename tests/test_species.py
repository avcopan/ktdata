"""Conformer and species model tests."""

from typing import Any

import numpy as np
import pytest
from autogeom import Geometry
from pydantic import ValidationError

from ktdata import Conformer, ElectronicLevel, Species


def make_geometry(symbols: list[str], spin: int = 0) -> Geometry:
    """Generate a geometry with random coordinates."""
    coordinates = np.random.default_rng().random((len(symbols), 3))
    return Geometry(symbols=symbols, coordinates=coordinates, charge=0, spin=spin)


def make_conformer(n: int = 2, **overrides: Any) -> Conformer:  # noqa: ANN401
    """Generate a dummy conformer of a certain number of hydrogen atoms."""
    defaults: dict[str, Any] = {
        "geometry": make_geometry(["H"] * n, spin=n % 2),
        "zero_energy": -1.0,
    }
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


def test_conformer_ground_degeneracy_is_2s_plus_1() -> None:
    """Conformer's ground level is at 0 with degeneracy 2S + 1: 2 for CH3."""
    ch3 = make_conformer(geometry=make_geometry(["C", "H", "H", "H"], spin=1))
    assert ch3.ground_level == ElectronicLevel(energy=0.0, degeneracy=2)


def test_conformer_ground_degeneracy_override() -> None:
    """Conformer's ground degeneracy can be overridden: 5 for O(3P2), not 2S + 1 = 3."""
    o = make_conformer(geometry=make_geometry(["O"], spin=2), ground_degeneracy=5)
    assert o.ground_level.degeneracy == 5


@pytest.mark.parametrize("energies", [[0.0], [-1.0], [226.5, 158.5]])
def test_conformer_rejects_bad_excited_levels(energies: list[float]) -> None:
    """Conformer rejects an excited level at or below 0, and unsorted levels."""
    levels = [ElectronicLevel(energy=e, degeneracy=1) for e in energies]
    with pytest.raises(ValidationError):
        make_conformer(excited_levels=levels)
