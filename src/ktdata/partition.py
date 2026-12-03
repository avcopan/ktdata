"""Partition function I/O models."""

from typing import Annotated, Any

from pydantic import BaseModel

from ktdata.types import FloatArray, Shape, Shaped

from .species import N, Species


class PartitionFunctionInput(BaseModel, frozen=True):
    """Input for a partition function calculation.

    Attributes:
        program: The requested executor.
        species: The species to calculate the partition function of.
        temperatures: Temperatures to calculate the partition function at.
        keywords: Program-specific keywords for the calculation.
    """

    program: str
    species: Species
    temperatures: Annotated[FloatArray, Shape(None)]
    keywords: dict[str, Any] = {}


class PartitionFunctionOutput(Shaped, frozen=True):
    """Output from a partition function calculation.

    Attributes:
        temperatures: Temperatures.
    """

    temperatures: Annotated[FloatArray, Shape(N)]
    z0: Annotated[FloatArray, Shape(N)]
    z1: Annotated[FloatArray, Shape(N)]
    z2: Annotated[FloatArray, Shape(N)]
    program: str
    program_version: str | None = None
