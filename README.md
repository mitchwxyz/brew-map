# Brew Map

Brew Map is a Python script that visualizes your installed Homebrew dependencies and generates an interactive network graph.

## How it works

The script runs the `brew deps --installed --formula` command to get a list of all your installed Homebrew formulas and their dependencies. It then uses the `networkx` and `pyvis` libraries to create a network graph of these dependencies.

## Usage

`brew-map`
```
optional arguments:
  -h, --help             Show this help message and exit
  -o, --output OUTPUT    Output HTML file path (default: ~/Desktop/brew_deps_map.html)
      --no-open          Don't automatically open the generated HTML file
```

## Output

The script will generate an HTML file named `brew_deps_map.html` on your desktop (or custom location). Open this file in your web browser to see the interactive dependency graph. Each formula is a node, and an edge from formula A to formula B means that A depends on B. You can hover over the nodes to see their names, drag them around to explore the graph, and zoom in/out to navigate the visualization.
