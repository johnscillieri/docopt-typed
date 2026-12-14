# Changelog

## 0.3.0 - 2026-12-13

Includes everything planned for 0.2.0, which was never published.

### Added

- Ship a `py.typed` marker so type checkers use the package's annotations.
- Declare support for Python 3.14 and 3.15.

### Changed

- Declare the license as the SPDX expression `MIT` in the package metadata.
- **Breaking:** a `<bool>` value that isn't a documented spelling, such as `banana`, keeps its original string instead of
  becoming `False`. Non-empty strings are truthy, so check for `is True` if you accept arbitrary input.
- **Breaking:** a positional written as `<name:type>` is converted and stored as `<name>` instead of `<name:type>`.

### Fixed

- Name the correct copyright holder in `LICENSE`.
- Convert `--option=<name:type>` when the name differs from the option's.
- Convert each value of a repeated argument. Repeated `<str>` options used to collapse into one string, and repeated
  `<bool>` options into `True`.
- Stop an option from taking its type from a longer option that ends the same way, such as `-s` from `--files <path>`.
- Leave flags and commands as booleans when a type hint follows them.
- Stop reading the next positional as a type: in `Usage: prog <name> <path>`, `<name>` used to become a `Path`. Positional
  hints now count only outside the usage section, and on the same line as the name.

## 0.1.2 - 2026-08-04

- Point the Issues URL at this repository.
- Clean up the code to pass Ruff's full rule set, with no change in behavior.

## 0.1.1 - 2025-09-30

- Add the MIT license, package classifiers, and nox test sessions.

## 0.1.0 - 2025-09-30

- Initial release.
