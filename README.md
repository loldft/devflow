# DevFlow

A small, local-first command-line toolkit for understanding the health of Python projects. No external dependencies, accounts, API keys, or network access are required.

**Status:** Early prototype (v0.1.0). Feedback and contributions are welcome. No adoption or download figures are claimed.

## Features

- Count Python files, physical lines, functions and classes.
- Count TODO and FIXME comments.
- Identify syntax errors and missing docstrings on public functions.
- Skip common dependency, build and cache directories, as well as symlinked files and folders.
- Export JSON for scripting and use strict mode as a simple CI check.

## Quick start

Requires Python 3.9 or newer. Download or clone the repository, open a terminal in its directory and run:

```sh
python devflow.py .
python devflow.py /path/to/project --json
python devflow.py /path/to/project --strict
```

On systems where Python 3 is named `python3`, use that command instead. Strict mode exits with code 1 when a finding is reported; invalid input exits with code 2.

## Run tests

```sh
python -m unittest -v
```

## Limitations

DevFlow currently analyzes Python source only. Its checks are intentionally simple and do not replace linters, security scanners or type checkers. It does not execute the analyzed code. It does not automatically honor project-specific ignore files yet.

## Roadmap

- Add configurable exclusions and rules.
- Improve reporting and test coverage.
- Explore support for additional languages.
- Add packaging and CI integration.

## Contributing

Open an issue describing a reproducible problem or a proposed improvement. For a pull request, include relevant tests, explain the change, and run the test suite locally.

## License

MIT. See LICENSE.
