#!/usr/bin/env python3
"""
Brew Map - Visualize Homebrew Formula Dependencies

This script creates an interactive network graph of installed Homebrew formulas
and their dependencies using networkx and pyvis.
"""

import argparse
import subprocess
import sys
from textwrap import dedent
from pathlib import Path

import networkx as nx
from pyvis.network import Network


def check_brew_installed() -> bool:
    """Check if Homebrew is installed and accessible."""
    try:
        subprocess.run(["brew", "--version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def get_brew_deps() -> str:
    """Runs the `brew deps --installed --formula` command and returns the output."""
    try:
        result = subprocess.run(
            ["brew", "deps", "--installed", "--formula"],
            capture_output=True,
            text=True,
            check=True,
        )
        if result.returncode != 0:
            raise RuntimeError(f"Error running brew command: {result.stderr}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to get brew dependencies: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError("Homebrew is not installed or not in PATH")


def parse_deps(output: str) -> dict[str, list[str]]:
    """
    Parses the output of the brew deps command and returns a dictionary of dependencies.

    Args:
        output: Raw output from brew deps command

    Returns:
        Dictionary mapping formula names to their dependencies
    """
    dependencies = {}

    if not output.strip():
        print("Warning: No dependencies found")
        return dependencies

    for line in output.strip().split("\n"):
        line = line.strip()
        if not line:
            continue

        # Handle different brew deps output formats
        if ": " in line:
            formula, deps_str = line.split(": ", 1)
        else:
            formula = line
            deps_str = ""

        formula = formula.strip()

        # Parse dependencies
        deps = []
        if deps_str:
            # Split by spaces and filter out empty strings
            deps = [dep.strip() for dep in deps_str.split() if dep.strip()]

        dependencies[formula] = deps

    return dependencies


def create_network_graph(dependencies: dict[str, list[str]]) -> Network:
    """
    Creates a network visualization from the dependencies dictionary.

    Args:
        dependencies: Dictionary mapping formulas to their dependencies

    Returns:
        PyVis Network object
    """
    # Create a directed graph
    G = nx.DiGraph()

    # Add nodes and edges
    for formula, deps in dependencies.items():
        # Add formula node
        G.add_node(formula, title=formula, group="formulas")

        # Add dependencies as edges
        for dep in deps:
            # Ensure dependency node exists
            G.add_node(dep, title=dep, group="dependencies")
            # Add edge from formula to dependency (formula depends on dep)
            G.add_edge(formula, dep)

    # Create PyVis network
    net = Network(
        notebook=True,
        cdn_resources="in_line",
        height="100vh",
        width="100vw",
    )

    # Configure physics
    net.set_options("""
    {
        "nodes": {
            "shape": "dot",
            "size": 15,
            "font": {
                "size": 16,
                "face": "arial"
            }
        },
        "edges": {
            "width": 1,
            "color": "gray",
            "smooth": true
        },
        "physics": {
            "enabled": true,
            "repulsion": {
                "nodeDistance": 200,
                "springLength": 0.1
            }
        }
    }
    """)

    # Convert networkx graph to pyvis network
    net.from_nx(G)

    # Customize node colors
    for node_id in net.get_nodes():
        node = net.get_node(node_id)
        if node["title"] in dependencies:
            node["color"] = "#4CAF50"  # Green for formulas
        else:
            node["color"] = "#2196F3"  # Blue for dependencies

    return net


def save_and_open_output(
    net: Network, output_path: Path, open_in_browser: bool
) -> None:
    """
    Save the network graph to HTML and open it.

    Args:
        net: PyVis Network object
        output_path: Path to save the HTML file
    """
    # TODO Handle file extension
    try:
        net.save_graph(str(output_path))
        print(f"✓ Network graph saved to: {output_path}")
    except Exception as e:
        print(f"✗ Failed to save output: {e}")
        return

    if not open_in_browser:
        try:
            print("✓ Opening in default browser...")
            import webbrowser

            webbrowser.open(f"file://{output_path.absolute()}")
        except Exception as e:
            print(f"✗ Failed to open output: {e}")


def main() -> int:
    """Main function to run the brew map application."""
    parser = argparse.ArgumentParser(
        description="Visualize Homebrew formula dependencies as an interactive network graph",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=dedent("""
            Examples:
            %(prog)s                    # Generate graph for all installed formulas
            %(prog)s -o ~/my_graph.html # Save to custom location
            %(prog)s --no-open          # Generate but don't open browser
        """),
    )

    parser.add_argument(
        "-o",
        "--output",
        help="Output HTML file path (default: ~/Desktop/brew_deps_map.html)",
        default=str(Path.home() / "Desktop" / "brew_deps_map.html"),
    )

    parser.add_argument(
        "--no-open",
        action="store_true",
        help="Don't automatically open the generated HTML file",
    )

    parser.add_argument(action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    print("🚀 Generating Brew Map...")

    # Check if brew is installed
    if not check_brew_installed():
        print("❌ Error: Homebrew is not installed or not in PATH")
        print("Please install Homebrew first: https://brew.sh/")
        return 1

    try:
        # Get brew dependencies
        brew_output = get_brew_deps()

        # Parse dependencies
        dependencies = parse_deps(brew_output)

        if not dependencies:
            print("⚠️  No dependencies found")
            return 0

        # Create network graph
        net = create_network_graph(dependencies)

        # Save and optionally open
        output_path = Path(args.output).expanduser().resolve()
        output_path.parent.mkdir(parents=True, exist_ok=True)

        save_and_open_output(net, output_path, args.no_open)

        print("✅ Brew Map completed successfully!")
        return 0

    except RuntimeError as e:
        print(f"❌ Runtime error: {e}")
        return 1
    except KeyboardInterrupt:
        print("\n🛑 Operation cancelled by user")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
