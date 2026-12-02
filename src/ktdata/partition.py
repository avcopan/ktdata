"""Partition function I/O models."""

from typing import Any

from pydantic import BaseModel

from ktdata.types import FloatArrayField

from .species import Species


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
    temperatures: tuple[float, ...]
    keywords: dict[str, Any] = {}


class PartitionFunctionOutput(BaseModel, frozen=True, arbitrary_types_allowed=True):
    """Output from a partition function calculation.

    Attributes:
        temperatures: Temperatures.
    """

    temperatures: FloatArrayField
    z0: FloatArrayField
    z1: FloatArrayField
    z2: FloatArrayField
    program: str
    program_version: str | None = None
