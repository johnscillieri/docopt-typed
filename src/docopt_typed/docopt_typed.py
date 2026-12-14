"""Thin wrapper around docopt-ng that converts parsed values to the annotated types"""

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from docopt import ParsedOptions, docopt

_EXAMPLE_DOC = """Usage:
  myprogram.py --speed=<int> INPUT_FILE [options]

Arguments:
  INPUT_FILE <path>       The path to read from

Options:
  -s, --speed=<int>       Speed in mph (integer)
  -v, --verbose=<bool>    Enable verbose logging (true/false) [default: false]
  -n, --name=<str>        Your name [default: Alice]
  -d, --debug             Enable debug mode (no value needed)

Examples:
  myprogram.py --speed=60 --verbose=true --name=Bob
"""


def _to_bool(value: str) -> bool:
    lowered = value.lower()
    if lowered in ("true", "1", "yes", "on"):
        return True
    if lowered in ("false", "0", "no", "off"):
        return False
    msg = f"not a boolean: {value!r}"
    raise ValueError(msg)


def _to_none(_value: str) -> None:
    return None


_TYPE_MAP: dict[str, Callable[[str], Any]] = {
    "int": int,
    "float": float,
    "bool": _to_bool,
    "boolean": _to_bool,
    "str": str,
    "string": str,
    "text": str,
    "complex": complex,
    "json": json.loads,
    "dict": json.loads,
    "list": json.loads,
    "bytes": str.encode,  # UTF-8 by default behavior of .encode()
    "path": Path,
    "file": Path,
    "filepath": Path,
    "dir": Path,
    "directory": Path,
    "none": _to_none,
    "null": _to_none,  # alias for none
}

# The usage section as docopt-ng finds it: the line containing "usage:" and the indented lines after it
_USAGE_SECTION = re.compile(r"^.*\busage:.*\n?(?:[ \t].*\n?)*", re.IGNORECASE | re.MULTILINE)


# The signature mirrors `docopt.docopt` so this stays a drop-in replacement, which is why
# `help` shadows a builtin and the booleans are positional.
def docopt_typed(
    doc: str,
    argv: list[str] | str | None = None,
    help: bool = True,  # noqa: A002, FBT001, FBT002
    version: Any = None,  # noqa: ANN401
    options_first: bool = False,  # noqa: FBT001, FBT002
) -> ParsedOptions:
    """Parse command-line arguments using docopt-ng and automatically convert types

    Values are converted according to the ``<type>`` or ``<name:type>`` hints in ``doc``. A
    value that does not fit its type keeps its original string.
    """
    raw_args = docopt(doc, argv=argv, default_help=help, version=version, options_first=options_first)

    args = ParsedOptions()
    for key, value in raw_args.items():
        name, converter = _resolve_hint(key, doc)
        # Alternatives such as `add <n:int>` and `scale <n:float>` share the name `<n>`, so
        # don't let the one that wasn't given overwrite the one that was.
        if args.get(name) in (None, []):
            args[name] = _convert(value, converter) if converter else value
    return args


def _convert(value: Any, converter: Callable[[str], Any]) -> Any:  # noqa: ANN401
    """Convert a parsed string, or each string of a repeated argument"""
    if isinstance(value, list):
        return [_convert(item, converter) for item in value]
    if not isinstance(value, str):  # flags, commands, counts, and arguments that were not given
        return value
    try:
        return converter(value)
    except (ValueError, TypeError):
        return value


def _resolve_hint(key: str, doc: str) -> tuple[str, Callable[[str], Any] | None]:
    """Find the name to store an argument under and the converter for its type hint, if any"""
    # A positional such as <speed:int> carries its own hint and is stored as <speed>.
    own_hint = re.fullmatch(r"<([^<>:]+):(\w+)>", key)
    if own_hint and (converter := _TYPE_MAP.get(own_hint[2].lower())):
        return f"<{own_hint[1]}>", converter

    # An option's hint is its argument, wherever that appears: --speed=<int> or --speed <mph:int>.
    # A positional's hint follows its name in a description: INPUT_FILE <path>. In the usage
    # section, whatever follows a positional is another positional.
    text = doc if key.startswith("-") else _USAGE_SECTION.sub("\n", doc, count=1)
    for separator in (r"[ \t]*=", r"[ \t]+"):
        # The lookbehind stops -s from matching the end of --files.
        match = re.search(rf"(?<![\w-]){re.escape(key)}{separator}<(?:[^<>:]+:)?(\w+)>", text)
        if match:
            return key, _TYPE_MAP.get(match[1].lower())
    return key, None


def _main() -> None:
    """Print the parsed types for the example usage above

    Running this module with ``--speed=60 --verbose=true --name=Bob input.txt`` reports
    speed as an int, verbose and debug as bools, name as a str, and INPUT_FILE as a Path.
    """
    args = docopt_typed(_EXAMPLE_DOC)
    print(args)

    print(f"Speed: {args.speed} ({type(args.speed)})")
    print(f"Verbose: {args.verbose} ({type(args.verbose)})")
    print(f"Name: {args.name} ({type(args.name)})")
    print(f"Debug: {args.debug} ({type(args.debug)})")
    print(f"INPUT_FILE: {args.INPUT_FILE} ({type(args.INPUT_FILE)})")


if __name__ == "__main__":
    _main()
