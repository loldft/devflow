"""DevFlow: local, dependency-free Python project health checks."""
import argparse
import ast
import json
import os
from pathlib import Path

__version__ = '0.1.0'
SKIP = {'.git', '.venv', 'venv', 'node_modules', '__pycache__', 'build', 'dist', '.tox', '.mypy_cache', '.pytest_cache'}


def scan(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError(f'Not a directory: {root}')
    report = {'files': 0, 'lines': 0, 'functions': 0, 'classes': 0, 'todos': 0, 'issues': []}
    for directory, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith('.') and not (Path(directory) / d).is_symlink())
        for name in sorted(names):
            path = Path(directory) / name
            if path.suffix != '.py' or path.is_symlink():
                continue
            relative = path.relative_to(root).as_posix()
            report['files'] += 1
            try:
                import tokenize
                with tokenize.open(path) as stream:
                    source = stream.read()
            except (OSError, UnicodeError, SyntaxError) as exc:
                report['issues'].append({'file': relative, 'line': 0, 'kind': 'read-error', 'message': str(exc)})
                continue
            report['lines'] += len(source.splitlines())
            import io
            try:
                for token in tokenize.generate_tokens(io.StringIO(source).readline):
                    if token.type == tokenize.COMMENT and any(word in token.string.upper() for word in ('TODO', 'FIXME')):
                        report['todos'] += 1
            except (tokenize.TokenError, IndentationError):
                pass
            try:
                tree = ast.parse(source, filename=relative)
            except (SyntaxError, ValueError) as exc:
                report['issues'].append({'file': relative, 'line': getattr(exc, 'lineno', None) or 0, 'kind': 'syntax-error', 'message': getattr(exc, 'msg', str(exc))})
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    report['functions'] += 1
                    if not node.name.startswith('_') and not ast.get_docstring(node):
                        report['issues'].append({'file': relative, 'line': node.lineno, 'kind': 'missing-docstring', 'message': node.name})
                elif isinstance(node, ast.ClassDef):
                    report['classes'] += 1
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', action='version', version=__version__)
    parser.add_argument('path', nargs='?', default='.', help='Project directory to scan')
    parser.add_argument('--json', action='store_true', help='Output machine-readable JSON')
    parser.add_argument('--strict', action='store_true', help='Return exit code 1 if any issues are found')
    args = parser.parse_args(argv)
    try:
        report = scan(args.path)
    except ValueError as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print('DevFlow project health report')
        for key in ('files', 'lines', 'functions', 'classes', 'todos'):
            print(f'{key.title():12} {report[key]}')
        print(f'Issues: {len(report["issues"])}')
        for issue in report['issues']:
            print(f'{issue["file"]}:{issue["line"]}: {issue["kind"]}: {issue["message"]}')
    return int(args.strict and bool(report['issues']))


if __name__ == '__main__':
    raise SystemExit(main())
