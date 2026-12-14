"""Test cases for docopt-typed wrapper"""

from pathlib import Path

import pytest

from docopt_typed import docopt_typed


def test_basic_parsing() -> None:
    """Test basic argument parsing with type conversion"""
    doc = """
    Test program

    Usage:
        test.py --speed=<int> --count=<float> --verbose=<bool>

    Options:
        --speed=<int>     Speed value (integer)
        --count=<float>   Count value (float)
        --verbose=<bool>  Verbose output (boolean)
    """

    # Test with integer, float, and boolean values
    test_args = ["--speed", "50", "--count", "3.2", "--verbose", "true"]
    args = docopt_typed(doc, test_args)

    print("=== Basic Parsing Test ===")
    print(f"Speed: {args.speed} (type: {type(args.speed)})")
    print(f"Count: {args.count} (type: {type(args.count)})")
    print(f"Verbose: {args.verbose} (type: {type(args.verbose)})")

    # Verify types
    assert isinstance(args.speed, int), f"Expected int, got {type(args.speed)}"
    assert isinstance(args.count, float), f"Expected float, got {type(args.count)}"
    assert isinstance(args.verbose, bool), f"Expected bool, got {type(args.verbose)}"

    # Verify values
    assert args.speed == 50, f"Expected speed=50, got {args.speed}"
    assert args.count == 3.2, f"Expected count=3.2, got {args.count}"
    assert args.verbose is True, f"Expected verbose=True, got {args.verbose}"

    print("✓ Basic parsing test passed\n")


def test_short_forms() -> None:
    """Test with short forms of arguments"""
    doc = """
    Test program with short forms

    Usage:
        test.py -s <int> -c <float> -v <bool>

    Options:
        -s <int>     Speed value (integer)
        -c <float>   Count value (float)
        -v <bool>    Verbose output (boolean)
    """

    test_args = ["-s", "100", "-c", "5.7", "-v", "false"]
    args = docopt_typed(doc, test_args)

    print("=== Short Forms Test ===")
    print(f"Speed: {args.s} (type: {type(args.s)})")
    print(f"Count: {args.c} (type: {type(args.c)})")
    print(f"Verbose: {args.v} (type: {type(args.v)})")

    # Verify types
    assert isinstance(args.s, int), f"Expected int, got {type(args.s)}"
    assert isinstance(args.c, float), f"Expected float, got {type(args.c)}"
    assert isinstance(args.v, bool), f"Expected bool, got {type(args.v)}"

    # Verify values
    assert args.s == 100, f"Expected speed=100, got {args.s}"
    assert args.c == 5.7, f"Expected count=5.7, got {args.c}"
    assert args.v is False, f"Expected verbose=False, got {args.v}"

    print("✓ Short forms test passed\n")


def test_string_and_other_types() -> None:
    """Test with string conversion and other types"""
    doc = """
    Test program with various types

    Usage:
        test.py --name=<str> --age=<int> --price=<float>

    Options:
        --name=<str>    Name value (string)
        --age=<int>     Age value (integer)
        --price=<float> Price value (float)
    """

    test_args = ["--name", "John Doe", "--age", "25", "--price", "99.99"]
    args = docopt_typed(doc, test_args)

    print("=== String and Other Types Test ===")
    print(f"Name: {args.name} (type: {type(args.name)})")
    print(f"Age: {args.age} (type: {type(args.age)})")
    print(f"Price: {args.price} (type: {type(args.price)})")

    # Verify types
    assert isinstance(args.name, str), f"Expected str, got {type(args.name)}"
    assert isinstance(args.age, int), f"Expected int, got {type(args.age)}"
    assert isinstance(args.price, float), f"Expected float, got {type(args.price)}"

    # Verify values
    assert args.name == "John Doe", f"Expected name='John Doe', got {args.name}"
    assert args.age == 25, f"Expected age=25, got {args.age}"
    assert args.price == 99.99, f"Expected price=99.99, got {args.price}"

    print("✓ String and other types test passed\n")


def test_boolean_conversions() -> None:
    """Test various boolean conversion scenarios"""
    doc = """
    Test program with boolean values

    Usage:
        test.py --debug=<bool> --force=<bool>

    Options:
        --debug=<bool>  Debug mode
        --force=<bool>  Force operation
    """

    # Test different boolean representations
    test_cases = [
        (["--debug", "true", "--force", "1"], True, True),
        (["--debug", "false", "--force", "0"], False, False),
        (["--debug", "yes", "--force", "no"], True, False),
    ]

    for test_args, expected_debug, expected_force in test_cases:
        args = docopt_typed(doc, test_args)

        print(f"Boolean Test: {test_args}")
        print(f"  Debug: {args.debug} (type: {type(args.debug)})")
        print(f"  Force: {args.force} (type: {type(args.force)})")

        assert args.debug == expected_debug, f"Expected debug={expected_debug}, got {args.debug}"
        assert args.force == expected_force, f"Expected force={expected_force}, got {args.force}"

    print("✓ Boolean conversions test passed\n")


def test_attribute_access() -> None:
    """Test that arguments can be accessed as attributes"""
    doc = """
    Test program for attribute access

    Usage:
        test.py --speed=<int> --count=<float>

    Options:
        --speed=<int>   Speed value
        --count=<float> Count value
    """

    test_args = ["--speed", "42", "--count", "1.5"]
    args = docopt_typed(doc, test_args)

    print("=== Attribute Access Test ===")
    # These should work without errors
    speed_val = args.speed
    count_val = args.count

    print(f"Direct access: speed={speed_val}, count={count_val}")

    # Test that we can use attributes normally
    assert speed_val == 42, f"Expected speed=42, got {speed_val}"
    assert count_val == 1.5, f"Expected count=1.5, got {count_val}"

    print("✓ Attribute access test passed\n")


@pytest.mark.parametrize("value", ["true", "TRUE", "1", "yes", "on"])
def test_true_spellings(value: str) -> None:
    """Every documented spelling of true converts, in any case"""
    assert docopt_typed("Usage: prog --flag=<bool>", ["--flag", value])["--flag"] is True


@pytest.mark.parametrize("value", ["false", "FALSE", "0", "no", "off"])
def test_false_spellings(value: str) -> None:
    """Every documented spelling of false converts, in any case"""
    assert docopt_typed("Usage: prog --flag=<bool>", ["--flag", value])["--flag"] is False


@pytest.mark.parametrize(
    ("type_name", "value"),
    [("bool", "banana"), ("int", "1.5"), ("float", "fast"), ("json", "{bad")],
)
def test_failed_conversion_keeps_original_string(type_name: str, value: str) -> None:
    """A value that does not fit its type is returned untouched"""
    assert docopt_typed(f"Usage: prog --opt=<{type_name}>", ["--opt", value])["--opt"] == value


@pytest.mark.parametrize(
    "doc",
    [
        "Usage: prog --speed=<speed:int>",
        "Usage: prog --speed=<mph:int>",
        "Usage: prog [options]\n\nOptions:\n  --speed <mph:int>  Speed",
        "Usage: prog [options]\n\nOptions:\n  -s, --speed=<mph:int>  Speed",
    ],
)
def test_named_hint_on_option(doc: str) -> None:
    """``<name:type>`` converts an option's value whatever the name is"""
    assert docopt_typed(doc, ["--speed", "5"])["--speed"] == 5


def test_named_hint_on_positional() -> None:
    """``<name:type>`` converts a positional and is stored without the type"""
    args = docopt_typed("Usage: prog <src:path> <count:int>", ["a.txt", "3"])

    assert args == {"<src>": Path("a.txt"), "<count>": 3}
    assert args.src == Path("a.txt")
    assert args.count == 3


def test_named_hint_with_unknown_type_is_untouched() -> None:
    """A colon in a name that is not a type hint leaves the argument alone"""
    assert docopt_typed("Usage: prog <host:port>", ["db:80"]) == {"<host:port>": "db:80"}


@pytest.mark.parametrize(("argv", "expected"), [(["add", "0"], 0), (["scale", "1.5"], 1.5)])
def test_same_name_with_different_types(argv: list[str], expected: float) -> None:
    """Alternatives sharing a name do not overwrite the one that was given"""
    args = docopt_typed("Usage:\n  prog add <n:int>\n  prog scale <n:float>", argv)

    assert args["<n>"] == expected
    assert type(args["<n>"]) is type(expected)


def test_repeated_arguments_convert_each_value() -> None:
    """Repeated options and positionals convert element by element"""
    doc = """Usage: prog [--n=<int>]... [--name=<str>]... FILE...

    Arguments:
      FILE <path>  Input files
    """
    args = docopt_typed(doc, ["--n=1", "--n=two", "--name=a", "--name=b", "x", "y"])

    assert args["--n"] == [1, "two"]
    assert args["--name"] == ["a", "b"]
    assert args["FILE"] == [Path("x"), Path("y")]


def test_repeated_named_positional() -> None:
    """``<name:type>...`` converts each value"""
    assert docopt_typed("Usage: prog <n:int>...", ["1", "2"]) == {"<n>": [1, 2]}


def test_hint_belongs_to_the_whole_name() -> None:
    """An option is not typed by a longer name that ends the same way"""
    doc = "Usage: prog [options]\n\nOptions:\n  --files <src:path>  Files\n  -s <count:int>      Count"
    args = docopt_typed(doc, ["--files", "x", "-s", "5"])

    assert args == {"--files": Path("x"), "-s": 5}


def test_neighbouring_hint_is_not_applied() -> None:
    """Commands, flags and positionals ignore a ``<name:type>`` that follows them"""
    args = docopt_typed("Usage: prog add --debug FILE <n:int>", ["add", "--debug", "7", "8"])

    assert args == {"add": True, "--debug": True, "FILE": "7", "<n>": 8}
    assert args["add"] is True


@pytest.mark.parametrize(
    "doc",
    [
        "Usage: prog <name> <path>",
        "Usage:\n  prog <name> <path>\n  prog --version",
        "Copy things.\n\nusage: prog <name> <path>\n\nArguments:\n  <name>\n  <path>  Where to put it",
        """
        Usage:
            prog <name> <path>

        Options:
            --version  Show the version
        """,
    ],
)
def test_neighbouring_positional_is_not_a_hint(doc: str) -> None:
    """A positional named like a type does not type the positional before it"""
    args = docopt_typed(doc, ["5", "6"])

    assert args["<name>"] == "5"
    assert args["<path>"] == "6"


def test_positional_hint_outside_usage() -> None:
    """Positional hints are read from the sections around the usage"""
    doc = "SRC <path> is copied.\n\nUsage: prog SRC <int>\n\nArguments:\n  <int> <int>  How many times"

    assert docopt_typed(doc, ["a", "2"]) == {"SRC": Path("a"), "<int>": 2}


def test_option_hint_in_usage() -> None:
    """Option hints still count in the usage section"""
    assert docopt_typed("Usage: prog --speed=<int> <path>", ["--speed=5", "x"]) == {"--speed": 5, "<path>": "x"}
