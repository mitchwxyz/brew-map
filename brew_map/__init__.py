"""Build the explorer from a snapshot of installed formulas."""

from pathlib import Path

import networkx as nx
from pyvis.network import Network


def analyze(dependencies, requested, leaves, sizes):
    graph = nx.DiGraph()
    graph.add_nodes_from(dependencies)
    graph.add_edges_from(
        (name, dep)
        for name, deps in dependencies.items()
        for dep in deps
        if dep in graph
    )
    roots = sorted(requested.intersection(graph))
    paths = nx.multi_source_dijkstra_path(graph, roots, weight=None) if roots else {}
    for name in graph:
        kind = "Requested" if name in requested else "Dependency"
        if name in leaves and not graph.in_degree(name) and name not in requested:
            kind = "Review"
        graph.nodes[name].update(
            kind=kind,
            kib=sizes.get(name),
            reason=paths.get(name, []),
            direct=sorted(graph.successors(name)),
            dependencies=sorted(nx.descendants(graph, name)),
            affected=sorted(nx.ancestors(graph, name)),
        )
    return graph


def render(dependencies, requested, leaves, sizes):
    graph = analyze(dependencies, requested, leaves, sizes)
    net = Network(directed=True)
    net.from_nx(graph)
    template = Path(__file__).with_name("explorer.html").read_text(encoding="utf-8")
    return net.templateEnv.from_string(template).render(
        nodes=net.nodes, edges=net.edges
    )
