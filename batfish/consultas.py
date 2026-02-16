from pybatfish.client.session import Session
from pybatfish.datamodel.flow import HeaderConstraints

NETWORK_NAME = "NatKubeDemo"
SNAPSHOT_NAME = "demo_snapshot"

def main():
    bf = Session(host="localhost")
    bf.set_network(NETWORK_NAME)
    bf.set_snapshot(SNAPSHOT_NAME)

    print("=== Dispositivos detectados ===")
    print(bf.q.nodeProperties().answer().frame())

    print("\n=== Tabla de enrutamiento (core1) ===")
    print(bf.q.routes(nodes="core1").answer().frame())

    print("\n=== Reachability: clientA (10.0.0.100) → clientB (10.0.1.100) ===")
    result = bf.q.reachability(
        headers=HeaderConstraints(srcIps="10.0.0.100", dstIps="10.0.1.100")
    ).answer().frame()
    print(result)

if __name__ == "__main__":
    main()
