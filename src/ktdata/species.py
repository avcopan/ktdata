"""Conformer and species models."""

from functools import total_ordering
from typing import Annotated, Self, TypeVar

from autogeom import Geometry
from pydantic import BaseModel, Field, StringConstraints, model_validator

N = TypeVar("N", bound=int)

# A name with no whitespace, comment markers (`!` in Chemkin and MESS, `#` in MESS)
# or quotes, so that it reads back as one token from any input file.
SpeciesName = Annotated[str, StringConstraints(pattern=r"""^[^\s!#"']+$""")]


@total_ordering
class ElectronicLevel(BaseModel, frozen=True):
    """Electronic level of a conformer.

    Attributes:
        energy: Energy above the ground level, in cm⁻¹.
        degeneracy: Degeneracy of the level, at least 1.
    """

    energy: float
    degeneracy: Annotated[int, Field(ge=1)]

    def __lt__(self, other: Self) -> bool:
        """Return whether this level sorts before `other`, by energy then degeneracy."""
        return (self.energy, self.degeneracy) < (other.energy, other.degeneracy)


class Conformer(BaseModel, frozen=True):
    """Conformer of a species, a complete model of its own.

    The ground electronic level is at energy 0, with degeneracy `ground_degeneracy`
    (by default ``geometry.spin + 1``, i.e. 2S + 1); only the levels above it are
    listed.

    Attributes:
        geometry: Geometry: symbols, coordinates (Å), charge, and spin (2S).
        frequencies: Real frequencies, in cm⁻¹, projected and scaled as needed; empty
            for an atom.
        symmetry_factor: Effective symmetry number, including any corrective factors.
        zero_energy: Zero-point-corrected energy, in hartree.
        excited_levels: Electronic levels above the ground level, sorted, each at an
            energy above 0.
        ground_degeneracy: Degeneracy of the ground level, if it isn't 2S + 1, as for
            the spin-orbit ground states of O(³P₂) (5) and the halogen atoms
            (²P₃/₂, 4).
    """

    geometry: Geometry
    frequencies: list[float] = Field(default_factory=list)
    symmetry_factor: float = 1.0
    zero_energy: float
    excited_levels: list[ElectronicLevel] = Field(default_factory=list)
    ground_degeneracy: Annotated[int, Field(ge=1)] | None = None

    @model_validator(mode="after")
    def validate_frequencies(self) -> Self:
        """Validate the number of frequencies."""
        num_atoms = self.atom_count
        if len(self.frequencies) > max(0, 3 * num_atoms - 5):
            msg = f"{num_atoms} atoms cannot have {len(self.frequencies)} frequencies."
            raise ValueError(msg)

        return self

    @model_validator(mode="after")
    def validate_excited_levels(self) -> Self:
        """Validate that the excited levels are above 0 and sorted."""
        nonpositive = [level for level in self.excited_levels if level.energy <= 0]
        if nonpositive:
            msg = f"Excited levels must be above 0: {nonpositive}"
            raise ValueError(msg)

        if self.excited_levels != sorted(self.excited_levels):
            msg = f"Unsorted excited levels: {self.excited_levels}"
            raise ValueError(msg)

        return self

    @property
    def is_atom(self) -> bool:
        """Whether the conformer is a single atom."""
        return self.atom_count == 1

    @property
    def atom_count(self) -> int:
        """Number of atoms."""
        return self.geometry.atom_count

    @property
    def ground_level(self) -> ElectronicLevel:
        """Ground electronic level: energy 0, degeneracy 2S + 1 unless overridden."""
        degeneracy = self.ground_degeneracy or self.geometry.spin + 1
        return ElectronicLevel(energy=0.0, degeneracy=degeneracy)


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
