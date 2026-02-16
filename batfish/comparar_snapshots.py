from pybatfish.client.session import Session

NETWORK_NAME = "NatKubeDemo"
REFERENCE = "snapshot_ref"
CANDIDATE = "snapshot_candidate"

def main():
    bf = Session(host="localhost")
    bf.set_network(NETWORK_NAME)

    print(f"Registrando snapshot reference: {REFERENCE}")
    bf.init_snapshot(REFERENCE, name="ref", overwrite=True)

    print(f"Registrando snapshot candidate: {CANDIDATE}")
    bf.init_snapshot(CANDIDATE, name="cand", overwrite=True)

    bf.set_snapshot("ref")
    bf.set_snapshot("cand")

    print("\n=== Cambios en rutas (compareRoutes) ===")
    routes_diff = bf.q.compareRoutes().answer().frame()
    print(routes_diff)

    print("\n=== Cambios en filtros/ACLs (compareFilters) ===")
    filters_diff = bf.q.compareFilters().answer().frame()
    print(filters_diff)

    print("\n=== Cambios en forwarding (compareForwarding) ===")
    fwd_diff = bf.q.compareForwarding().answer().frame()
    print(fwd_diff)

if __name__ == "__main__":
    main()
