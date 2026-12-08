"""Partition function I/O models."""

from typing import Annotated, Any

from autogeom.types import FloatArray, Shape, Shaped
from pydantic import BaseModel

from .species import N, Species


class PartitionFunctionInput(BaseModel, frozen=True):
    """Input for a partition function calculation.

    Attributes:
        program: Program to run, e.g. ``"messpf"``.
        species: Species to compute the partition function of.
        temperatures: Temperatures, in K.
        keywords: Program-specific settings, e.g. messpf's temperature increment.
    """

    program: str
    species: Species
    temperatures: Annotated[FloatArray, Shape(None)]
    keywords: dict[str, Any] = {}


class PartitionFunctionOutput(Shaped, frozen=True):
    """Output of a partition function calculation.

    Attributes:
        temperatures: Temperatures, in K, ascending, as computed (messpf adds 298.2 K).
        z0: ln Q, with Q per cm³ and relative to the lowest conformer's
            zero-point-corrected energy.
        z1: First temperature derivative of ln Q, in K⁻¹.
        z2: Second temperature derivative of ln Q, in K⁻².
        program: Program that computed the partition function.
        program_version: Version of that program, if known.
    """

    temperatures: Annotated[FloatArray, Shape(N)]
    z0: Annotated[FloatArray, Shape(N)]
    z1: Annotated[FloatArray, Shape(N)]
    z2: Annotated[FloatArray, Shape(N)]
    program: str
    program_version: str | None = None
