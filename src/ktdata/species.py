"""Conformer and species models."""

from functools import total_ordering
from typing import Annotated, Self, TypeVar

from autogeom.types import FloatArray, Len, Shape, Shaped
from pydantic import BaseModel, Field, StringConstraints, model_validator

N = TypeVar("N", bound=int)

# A name with no whitespace, comment markers (`!` in Chemkin and MESS, `#` in MESS)
# or quotes, so that it reads back as one token from any input file.
SpeciesName = Annotated[str, StringConstraints(pattern=r"""^[^\s!#"']+$""")]


@total_ordering
class ElectronicLevel(BaseModel, frozen=True):
    """Electronic level of a conformer.

    Attributes:
        energy: Energy above the lowest level, in cm⁻¹.
        degeneracy: Degeneracy of the level, at least 1.
    """

    energy: float
    degeneracy: Annotated[int, Field(ge=1)]

    def __lt__(self, other: Self) -> bool:
        """Return whether this level sorts before `other`, by energy then degeneracy."""
        return (self.energy, self.degeneracy) < (other.energy, other.degeneracy)


class Conformer(Shaped, frozen=True):
    """Conformer of a species, a complete model of its own.

    Attributes:
        symbols: Atomic symbols, e.g. ``["H", "O", "H"]``.
        coordinates: Cartesian coordinates, in Å, shape ``(N, 3)`` and ordered like
            `symbols`.
        frequencies: Real frequencies, in cm⁻¹, projected and scaled as needed; empty
            for an atom.
        symmetry_factor: Effective symmetry number, including any corrective factors.
        electronic_levels: Electronic levels, sorted, the first at 0.
        zero_energy: Zero-point-corrected energy, in hartree.
    """

    symbols: Annotated[list[str], Len(N)]
    coordinates: Annotated[FloatArray, Shape(N, 3)]
    frequencies: list[float] = Field(default_factory=list)
    symmetry_factor: float = 1.0
    electronic_levels: list[ElectronicLevel]
    zero_energy: float

    @property
    def is_atom(self) -> bool:
        """Whether the conformer is a single atom."""
        return len(self.symbols) == 1

    @property
    def atom_count(self) -> int:
        """Number of atoms."""
        return len(self.symbols)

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
        """Validate that the electronic levels are sorted and start at 0."""
        if self.electronic_levels[0].energy != 0:
            msg = f"Non-zero ground-state electronic level: {self.electronic_levels[0]}"
            raise ValueError(msg)

        if self.electronic_levels != sorted(self.electronic_levels):
            msg = f"Unsorted electronic levels: {self.electronic_levels}"
            raise ValueError(msg)

        return self


class Species(BaseModel, frozen=True):
    """Species, made of one or more conformers.

    Attributes:
        name: Label for the species, with no whitespace, comment markers (`!`, `#`)
            or quotes.
        conformers: Conformers of the species.
    """

    name: SpeciesName
    conformers: list[Conformer]

    @property
    def ground_energy(self) -> float:
        """Lowest zero-point-corrected energy of the conformers, in hartree."""
        return min(c.zero_energy for c in self.conformers)
