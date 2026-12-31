# Brew Map

Explore installed Homebrew formulas in a single offline HTML file. Brew Map reads your installation; it never removes or changes packages.

## Run

From the repository with Homebrew and [uv](https://docs.astral.sh/uv/) installed (Python 3.13+):

```sh
uv run brew-map
uv run brew-map --no-open -o ~/my-map.html
```

By default Brew Map writes `~/Desktop/brew_deps_map.html` and opens it in your browser. Rerun to refresh the snapshot. The file includes your formula names and disk usage, so review it before sharing.

## Explore

- **Click a formula** to keep it and its direct and indirect dependencies in color. Everything else turns gray without moving the graph. Arrows point to direct dependencies.
- **Click empty space or press Escape** to restore all colors. Drag to rearrange and scroll to zoom.
- **Shift-click** to highlight formulas that depend on the selected formula instead. This is not a guarantee that removal is safe.
- Hover for size, dependency counts, and an installation path when available. With the map focused, use Left and Right to cycle through formulas alphabetically (hold Shift for dependents).
- Orange review candidates are dependency leaves reported by `brew leaves --installed-as-dependency` with no incoming formula edges that aren't marked requested. External scripts might still use them.

Green indicates formulas Homebrew marks as installed on request, blue other dependencies, and orange review candidates. Sizes come from `du -sk` across all installed versions in each Cellar directory, excluding other formulas' sizes.

The graph uses `brew deps --installed --formula --direct` and includes only installed formulas. Declared dependencies can differ from runtime links. Casks are not graphed, although Homebrew considers them when identifying leaves.

## Test

```sh
uv run python -m unittest
```
