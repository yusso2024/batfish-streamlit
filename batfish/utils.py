import json
from pyvis.network import Network

def load_topology(snapshot_path):
    topo_file = f"{snapshot_path}/topology/layer1_topology.json"
    with open(topo_file) as f:
        return json.load(f)

def build_topology_graph(snapshot_path, height="600px", width="100%"):
    topo = load_topology(snapshot_path)

    net = Network(height=height, width=width, directed=False)
    net.barnes_hut()

    # Colores por tipo de nodo
    def node_color(name):
        if "core" in name:
            return "#ffcc00"   # amarillo
        if "edge" in name:
            return "#00aaff"   # azul
        return "#cccccc"       # gris

    # Agregar nodos
    for node in topo["nodes"]:
        name = node["name"]
        net.add_node(
            name,
            label=name,
            color=node_color(name),
            shape="dot",
            size=20
        )

    # Agregar enlaces
    for edge in topo["edges"]:
        net.add_edge(
            edge["node1"],
            edge["node2"],
            title=f"{edge['interface1']} ↔ {edge['interface2']}"
        )

    return net
