"""Run the analysis chain and record exact output and exit codes."""
import argparse
import os
from pathlib import Path
import shlex
import subprocess
import sys


CHECKS = [
    ('Black', ['black', '--check', '--diff', 'src', 'tests']),
    ('Flake8', ['flake8', 'src', '--extend-ignore=CCR001']),
    ('Cognitive complexity', ['flake8', 'src', '--select=CCR001', '--max-cognitive-complexity=7']),
    ('Pyrefly', ['pyrefly', 'check', '--config', 'pyrefly.toml']),
    ('Vulture', ['vulture', 'src', 'vulture_whitelist.py']),
    ('Bandit', ['bandit', '-r', 'src']),
    ('Pytest', [sys.executable, '-m', 'pytest']),
]
EXTRA = [('Vulture tests', ['vulture', 'tests']), ('Bandit tests', ['bandit', '-r', 'tests'])]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['before', 'after', 'extra'])
    args = parser.parse_args()
    checks = EXTRA if args.mode == 'extra' else CHECKS
    destination = Path('reports') / f'{args.mode}.md'
    destination.parent.mkdir(exist_ok=True)
    failed = False
    with destination.open('w', encoding='utf-8') as report:
        report.write(f'# Static analysis: {args.mode}\n\n')
        report.write(f'Commit: {os.getenv("GITHUB_SHA", "local run")}\n\n')
        for name, command in checks:
            if args.mode == 'before' and name == 'Vulture':
                command = ['vulture', 'src']
            print(f'\n=== {name}: {shlex.join(command)} ===', flush=True)
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
            print(result.stdout, end='')
            print(f'Exit code: {result.returncode}', flush=True)
            report.write(f'## {name}\n\nCommand: `{shlex.join(command)}`\n\nExit code: {result.returncode}\n\n~~~~text\n{result.stdout}\n~~~~\n\n')
            report.flush()
            if result.returncode:
                failed = True
                if args.mode == 'after':
                    break
    return int(failed)


if __name__ == '__main__':
    sys.exit(main())
