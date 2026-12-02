"""ktdata tests."""

import ktdata


def test_stub() -> None:
    """Stub test to ensure the test suite runs."""
    print(ktdata.__version__)  # noqa: T201


def test__greet() -> None:
    """Test the greet function."""
    assert ktdata.greet("World") == "Hello, World!"


def test__greet_jim() -> None:
    """Test the greet_jim function."""
    assert ktdata.greet_jim() == "Hello, Jim!"
