"""ktdata tests."""

import ktdata


def test__species() -> None:
    """Build and print an electronic level and a conformer (a starter to live-test)."""
    level = ktdata.ElectronicLevel(energy=0.0, degeneracy=2)
    conformer = ktdata.Conformer(
        symbols=("C", "H", "H", "H"),
        coordinates=[
            [0.0, 0.0, 0.0],
            [1.079, 0.0, 0.0],
            [-0.5395, 0.9344, 0.0],
            [-0.5395, -0.9344, 0.0],
        ],
        electronic_levels=(level,),
        zero_energy=-123.456789,
    )
    species = ktdata.Species(name="CH4", conformers=(conformer,))
    print(species)  # noqa: T201
