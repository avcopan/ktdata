"""Conformer and species model tests."""

import ktdata


def test_species_builds_from_plain_lists() -> None:
    """A species builds from plain lists and nested models (a starter to live-test)."""
    level = ktdata.ElectronicLevel(energy=0.0, degeneracy=2)
    conformer = ktdata.Conformer(
        symbols=["C", "H", "H", "H"],
        coordinates=[
            [0.0, 0.0, 0.0],
            [1.079, 0.0, 0.0],
            [-0.5395, 0.9344, 0.0],
            [-0.5395, -0.9344, 0.0],
        ],
        electronic_levels=[level],
        zero_energy=-123.456789,
    )
    species = ktdata.Species(name="CH4", conformers=[conformer])
    print(species)  # noqa: T201
