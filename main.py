import subprocess
from pathlib import Path

import networkx as nx
from pyvis.network import Network


def get_brew_deps():
    """Runs the `brew deps --installed --formula` command and returns the output."""
    result = subprocess.run(["brew", "deps", "--installed", "--formula"], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Error running brew command: {result.stderr}")
    return result.stdout

def parse_deps(output):
    """Parses the output of the brew deps command and returns a dictionary of dependencies."""
    dependencies = {}
    for line in output.strip().split("\n"):
        parts = line.split(": ")
        formula = parts[0]
        if len(parts) > 1 and parts[1]:
            deps = parts[1].split(" ")
            dependencies[formula] = deps
        else:
            dependencies[formula] = []
    return dependencies

def main():
    """Generates a network visualization of installed brew formula dependencies."""
    brew_output = get_brew_deps()
    dependencies = parse_deps(brew_output)

    net = Network(
        notebook=True,
        cdn_resources="in_line",
        height="100vh", width="100vw",  # 100% of view height/width
    )
    net.from_nx(nx.from_dict_of_lists(dependencies))

    desktop_path = Path.home() / "Desktop"
    output_path = desktop_path / "brew_deps_map.html"
    net.show(str(output_path))

if __name__ == "__main__":
    main()
