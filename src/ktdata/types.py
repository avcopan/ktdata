"""Array types and Pydantic fields for NumPy arrays."""

from typing import Annotated

import numpy as np
from numpy import typing as npt
from pydantic import BeforeValidator, PlainSerializer
from pydantic.functional_validators import SkipValidation

FloatArray = npt.NDArray[np.float64]


def _float_array_validator(obj: object) -> FloatArray:
    return np.array(obj, dtype=np.float64)


def _float_array_serializer(arr: FloatArray) -> list:
    return arr.tolist()


FloatArrayField = Annotated[
    SkipValidation[FloatArray],
    BeforeValidator(_float_array_validator),
    PlainSerializer(_float_array_serializer, return_type=list),
]
"""Float array field, serialized as nested lists."""
