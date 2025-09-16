# Brew Map

Brew Map is a simple Python script that visualizes your installed Homebrew dependencies and generates an interactive network graph.

## How it works

The script runs the `brew deps --installed --formula` command to get a list of all your installed Homebrew formulas and their dependencies. It then uses the `networkx` and `pyvis` libraries to create a network graph of these dependencies.

## Installation and Usage

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/brew-map.git
    cd brew-map
    ```

2.  **Install dependencies:**
    Make sure you have Python 3 installed. You can install the required Python libraries using pip:
    ```bash
    pip install networkx pyvis
    ```

3.  **Run the script:**
    ```bash
    python main.py
    ```

## Output

The script will generate an HTML file named `brew_deps.html` on your desktop. Open this file in your web browser to see the interactive dependency graph. Each formula is a node, and an edge from formula A to formula B means that A depends on B. You can hover over the nodes to see their names and drag them around to explore the graph.

