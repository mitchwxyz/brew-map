"""Export a local, interactive Homebrew dependency explorer."""

import argparse
import subprocess
import sys
import webbrowser
from pathlib import Path

from brew_map import render


def brew(*args: str) -> str:
    try:
        return subprocess.run(
            ["brew", *args], capture_output=True, text=True, check=True
        ).stdout.strip()
    except FileNotFoundError as exc:
        raise RuntimeError("Homebrew is not installed or not in PATH") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"brew {' '.join(args)} failed: {exc.stderr.strip()}"
        ) from exc


def parse_deps(output: str) -> dict[str, list[str]]:
    dependencies = {}
    for line in output.splitlines():
        formula, _, deps = line.partition(":")
        if formula.strip():
            dependencies[formula.strip()] = deps.split()
    return dependencies


def installed_sizes(cellar: Path, names: set[str]) -> dict[str, int]:
    # Measure all installed versions together, without following symlinks.
    paths = [
        cellar / name
        for name in sorted(names)
        if Path(name).name == name and name != ".."
    ]
    if not paths:
        return {}
    result = subprocess.run(
        ["du", "-sk", *paths], check=False, capture_output=True, text=True
    )
    if result.returncode:
        print(
            f"Warning: incomplete disk usage: {result.stderr.strip()}", file=sys.stderr
        )
    sizes = {}
    for line in result.stdout.splitlines():
        size, path = line.split("\t", 1)
        sizes[Path(path).name] = int(size)
    return sizes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path.home() / "Desktop/brew_deps_map.html",
        help="Output HTML file path (default: %(default)s)",
    )
    parser.add_argument("--no-open", action="store_true", help="Don't open the browser")
    args = parser.parse_args()
    try:
        path = args.output.expanduser().resolve()
        if path.suffix != ".html":
            raise RuntimeError("Output path must end in .html")
        dependencies = parse_deps(brew("deps", "--installed", "--formula", "--direct"))
        if not dependencies:
            print("No installed formulas found.")
            return 0
        requested = set(
            brew("list", "--formula", "--installed-on-request").splitlines()
        )
        leaves = set(brew("leaves", "--installed-as-dependency").splitlines())
        sizes = installed_sizes(Path(brew("--cellar")), set(dependencies))
        html = render(dependencies, requested, leaves, sizes)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(html, encoding="utf-8")
        print(f"Saved {len(dependencies)} formulas to {path}")
        if not args.no_open and not webbrowser.open(path.as_uri()):
            print(
                "Could not open browser. Open the saved file manually.", file=sys.stderr
            )
        return 0
    except KeyboardInterrupt:
        return 1
    except (OSError, RuntimeError, ValueError, webbrowser.Error) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
