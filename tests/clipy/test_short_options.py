"""Short options use the active command's argument names."""

from unittest.mock import patch

import pytest

import clipy


@pytest.mark.parametrize("options", [["-a", "-b", "-n", "4"], ["-abn", "4"], ["-abn4"]])
def test_flags_and_typed_value(options):
    @clipy.Command
    def func(a: bool = False, b: bool = False, n: int = 0):
        return a, b, n

    with patch("sys.argv", ["test.py", *options]):
        assert func() == (True, True, 4)


def test_explicit_flag_value_applies_to_last_flag():
    @clipy.Command
    def func(a: bool = False, b: bool = False):
        return a, b

    with patch("sys.argv", ["test.py", "-ab", "false"]):
        assert func() == (True, False)


def test_short_help(capsys):
    @clipy.Command
    def func():
        pytest.fail("help must not execute the command")

    with patch("sys.argv", ["test.py", "-h"]), pytest.raises(SystemExit) as error:
        func()
    assert error.value.code == 0
    assert "--help" in capsys.readouterr().out


def test_explicit_h_takes_precedence():
    @clipy.Command
    def func(h: int = 0):
        return h

    with patch("sys.argv", ["test.py", "-h", "5"]):
        assert func() == 5


def test_unknown_flag_in_group():
    @clipy.Command
    def func(a: bool = False):
        return a

    with patch("sys.argv", ["test.py", "-az"]), pytest.raises(SystemExit) as error:
        func()
    assert error.value.code != 0


def test_end_of_options():
    @clipy.Command
    def func(name: str = ""):
        return name

    with patch("sys.argv", ["test.py", "--", "-ab"]):
        assert func() == "-ab"
