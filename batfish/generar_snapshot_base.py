import os
import json
import tarfile
from datetime import datetime

SNAPSHOT_NAME = "snapshot_natkube"

configs = {
    "edge1.cfg": """hostname edge1
interface Gig0/0
  ip address 10.0.0.1 255.255.255.0
interface Gig0/1
  ip address 172.16.0.1 255.255.255.252
router ospf 1
  network 10.0.0.0 0.0.0.255 area 0
  network 172.16.0.0 0.0.0.3 area 0
""",
    "edge2.cfg": """hostname edge2
interface Gig0/0
  ip address 10.0.1.1 255.255.255.0
interface Gig0/1
  ip address 172.16.0.5 255.255.255.252
router ospf 1
  network 10.0.1.0 0.0.0.255 area 0
  network 172.16.0.4 0.0.0.3 area 0
""",
    "core1.cfg": """hostname core1
interface Gig0/0
  ip address 172.16.0.2 255.255.255.252
interface Gig0/1
  ip address 172.16.0.6 255.255.255.252
router ospf 1
  network 172.16.0.0 0.0.0.3 area 0
  network 172.16.0.4 0.0.0.3 area 0
""",
    "core2.cfg": """hostname core2
interface Gig0/0
  ip address 10.10.10.1 255.255.255.0
router ospf 1
  network 10.10.10.0 0.0.0.255 area 0
"""
}

layer1_topology = {
    "nodes": [
        {"name": "edge1"},
        {"name": "edge2"},
        {"name": "core1"},
        {"name": "core2"}
    ],
    "edges": [
        {
            "node1": "edge1",
            "interface1": "Gig0/1",
            "node2": "core1",
            "interface2": "Gig0/0"
        },
        {
            "node1": "edge2",
            "interface1": "Gig0/1",
            "node2": "core1",
            "interface2": "Gig0/1"
        }
    ]
}

hosts = {
    "hosts": [
        {
            "name": "clientA",
            "ip": "10.0.0.100",
            "location": {"node": "edge1", "interface": "Gig0/0"}
        },
        {
            "name": "clientB",
            "ip": "10.0.1.100",
            "location": {"node": "edge2", "interface": "Gig0/0"}
        }
    ]
}

routing_tables = {
    "edge1_routes.json": {
        "routes": [
            {
                "network": "0.0.0.0/0",
                "nextHop": "172.16.0.2",
                "protocol": "static"
            }
        ]
    },
    "core1_routes.json": {
        "routes": [
            {
                "network": "10.0.0.0/24",
                "nextHop": "172.16.0.1",
                "protocol": "ospf"
            },
            {
                "network": "10.0.1.0/24",
                "nextHop": "172.16.0.5",
                "protocol": "ospf"
            }
        ]
    }
}

metadata = {
    "description": "Snapshot completo para demo NatKube",
    "version": "1.0",
    "author": "Yussel Castrizano",
    "generated_by": "NatKube Demo Portal",
    "date": datetime.now().strftime("%Y-%m-%d")
}

def write_file(path, content, is_json=False):
    with open(path, "w") as f:
        if is_json:
            json.dump(content, f, indent=2)
        else:
            f.write(content)

def create_snapshot():
    print(f"Creando snapshot base: {SNAPSHOT_NAME}")

    dirs = [
        f"{SNAPSHOT_NAME}/configs",
        f"{SNAPSHOT_NAME}/topology",
        f"{SNAPSHOT_NAME}/hosts",
        f"{SNAPSHOT_NAME}/routing_tables",
        f"{SNAPSHOT_NAME}/metadata"
    ]

    for d in dirs:
        os.makedirs(d, exist_ok=True)

    for filename, content in configs.items():
        write_file(f"{SNAPSHOT_NAME}/configs/{filename}", content)

    write_file(f"{SNAPSHOT_NAME}/topology/layer1_topology.json", layer1_topology, is_json=True)
    write_file(f"{SNAPSHOT_NAME}/hosts/host_definitions.json", hosts, is_json=True)

    for filename, content in routing_tables.items():
        write_file(f"{SNAPSHOT_NAME}/routing_tables/{filename}", content, is_json=True)

    write_file(f"{SNAPSHOT_NAME}/metadata/snapshot_metadata.json", metadata, is_json=True)

    print("Snapshot base creado.")

def compress_snapshot():
    tgz_name = f"{SNAPSHOT_NAME}.tgz"
    print(f"Comprimiendo en {tgz_name}...")

    with tarfile.open(tgz_name, "w:gz") as tar:
        tar.add(SNAPSHOT_NAME, arcname=SNAPSHOT_NAME)

    print("Archivo comprimido listo.")

if __name__ == "__main__":
    create_snapshot()
    compress_snapshot()
    print("Proceso completado.")
