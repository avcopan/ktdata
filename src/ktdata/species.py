"""Conformer and species models."""

from functools import total_ordering
from typing import Annotated, Self, TypeVar

from pydantic import BaseModel, Field, model_validator

from ktdata.types import FloatArray, Len, Shape, Shaped

N = TypeVar("N", bound=int)


@total_ordering
class ElectronicLevel(BaseModel, frozen=True):
    """Electronic level of a conformer.

    Attributes:
        energy: Energy above the lowest level, in cm⁻¹.
        degeneracy: Degeneracy of the level.
    """

    energy: float
    degeneracy: Annotated[int, Field(ge=1)]

    def __lt__(self, other: Self) -> bool:
        """Return True if this level should sort before other."""
        return (self.energy, self.degeneracy) < (other.energy, other.degeneracy)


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

    @model_validator(mode="after")
    def validate_frequencies(self) -> Self:
        """Validate the number of frequencies."""
        num_atoms = len(self.symbols)
        if len(self.frequencies) > max(0, 3 * num_atoms - 5):
            msg = f"{num_atoms} atoms cannot have {len(self.frequencies)} frequencies."
            raise ValueError(msg)

        return self

    @model_validator(mode="after")
    def validate_electronic_levels(self) -> Self:
        """Validate the number of electronic levels."""
        if self.electronic_levels[0].energy != 0:
            msg = f"Non-zero ground-state electronic level: {self.electronic_levels[0]}"
            raise ValueError(msg)

        if self.electronic_levels != sorted(self.electronic_levels):
            msg = f"Unsorted electronic levels: {self.electronic_levels}"
            raise ValueError(msg)

        return self


class Species(BaseModel, frozen=True):
    """A species composed of one or more conformers.

    Attributes:
        name: A label for the species (alphanumeric with underscores).
        conformers: A sequence of conformers defining the species.
    """

    name: str
    conformers: list[Conformer]
