"""CLI argument handling with postponed annotations."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

from clipy import Command


def test_postponed_parameters():
    @Command
    def convert(count: int, paths: list[Path], verbose: bool = False):
        return count, paths, verbose

    with patch("sys.argv", ["convert", "3", "--paths", "a", "b", "--verbose"]):
        result = convert()  # pylint: disable=no-value-for-parameter
        assert result == (3, [Path("a"), Path("b")], True)

    assert "--paths <list>" in convert.usage
    assert "COUNT:int" in convert.get_help()


def test_postponed_class_command():
    class Scale(Command):
        def __call__(self, factor: float = 1.0):
            return factor * 2

    with patch("sys.argv", ["scale", "--factor", "2.5"]):
        assert Scale()() == 5.0


def test_postponed_cast_error(capsys):
    @Command
    def convert(count: int):
        return count

    with patch("sys.argv", ["convert", "--count", "abc"]), pytest.raises(SystemExit):
        convert()  # pylint: disable=no-value-for-parameter
    assert "expected argument of type: int" in capsys.readouterr().out


def test_subcommand_does_not_resolve_return_type_during_class_definition():
    class Group(Command):
        @Command
        def repeat(self, count: int) -> "Group":
            self.count = count
            return self

    with patch("sys.argv", ["group", "repeat", "4"]):
        assert Group()().count == 4
