"""Conformer and species models."""

from typing import Annotated, TypeVar

from pydantic import BaseModel, Field

from ktdata.types import FloatArray, Len, Shape, Shaped

N = TypeVar("N", bound=int)


class ElectronicLevel(BaseModel, frozen=True):
    """Electronic level of a conformer.

    Attributes:
        energy: Energy above the lowest level, in cm⁻¹.
        degeneracy: Degeneracy of the level.
    """

    energy: float
    degeneracy: int


class Conformer(Shaped, frozen=True):
    """Conformer of a species, a complete model of its own.

    Attributes:
        symbols: Atomic symbols, e.g. ``["H", "O", "H"]``.
        coordinates: Cartesian coordinates in Angstroms, shape ``(N, 3)`` and ordered
            like `symbols`.
        frequencies: Real frequencies (cm-1), projected and scaled if needed.
        symmetry_factor: The effective symmetry number, which may contain any
            additional corrective factors.
        electronic_levels: Electronic energy levels.
        zero_energy: The zero-point corrected energy (Hartree).
    """

    symbols: Annotated[list[str], Len(N)]
    coordinates: Annotated[FloatArray, Shape(N, 3)]
    frequencies: list[float] = Field(default_factory=list)
    symmetry_factor: float = 1.0
    electronic_levels: list[ElectronicLevel]
    zero_energy: float


class Species(BaseModel, frozen=True):
    """A species composed of one or more conformers.

    Attributes:
        name: A label for the species (alphanumeric with underscores).
        conformers: A sequence of conformers defining the species.
    """

    name: str
    conformers: list[Conformer]
