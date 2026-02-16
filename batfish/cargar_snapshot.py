from pybatfish.client.session import Session

NETWORK_NAME = "NatKubeDemo"
SNAPSHOT_PATH = "snapshot_natkube"   # puedes cambiar a snapshot_ref o snapshot_candidate
SNAPSHOT_NAME = "demo_snapshot"      # nombre lógico dentro de Batfish

def main():
    bf = Session(host="localhost")

    print(f"Usando red: {NETWORK_NAME}")
    bf.set_network(NETWORK_NAME)

    print(f"Cargando snapshot desde {SNAPSHOT_PATH} como {SNAPSHOT_NAME}...")
    bf.init_snapshot(
        SNAPSHOT_PATH,
        name=SNAPSHOT_NAME,
        overwrite=True
    )

    print("Snapshot cargado correctamente.")

if __name__ == "__main__":
    main()
