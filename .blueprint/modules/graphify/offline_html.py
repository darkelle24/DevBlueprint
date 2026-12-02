"""Render the official self-contained Canvas view from the saved graph."""
import sys
from collections import defaultdict
from pathlib import Path

from graphify.exporters.html_large import to_large_html
from graphify.paths import load_node_link_graph


if __name__ == "__main__":
    output = Path(sys.argv[1])
    graph = load_node_link_graph(output / "graph.json")
    communities = defaultdict(list)
    for symbol, data in graph.nodes(data=True):
        communities[data.get("community", 0)].append(symbol)
    if not to_large_html(graph, communities, str(output / "graph.html")):
        raise SystemExit("Graphify could not generate the offline visualization")
