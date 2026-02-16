import os
import shutil

BASE = "snapshot_natkube"
REF = "snapshot_ref"
CAND = "snapshot_candidate"

CORE1_REF_CFG = """hostname core1
interface Gig0/0
  ip address 172.16.0.2 255.255.255.252
interface Gig0/1
  ip address 172.16.0.6 255.255.255.252
router ospf 1
  network 172.16.0.0 0.0.0.3 area 0
  network 172.16.0.4 0.0.0.3 area 0
!
router bgp 65000
  neighbor 172.16.0.1 remote-as 65010
  neighbor 172.16.0.1 description edge1
  address-family ipv4
    neighbor 172.16.0.1 activate
    neighbor 172.16.0.1 route-map RM-IN in
!
route-map RM-IN permit 10
  match ip address prefix-list ALL
!
ip prefix-list ALL seq 5 permit 0.0.0.0/0 le 32
"""

CORE1_CAND_CFG = """hostname core1
interface Gig0/0
  ip address 172.16.0.2 255.255.255.252
interface Gig0/1
  ip address 172.16.0.6 255.255.255.252
router ospf 1
  network 172.16.0.0 0.0.0.3 area 0
  network 172.16.0.4 0.0.0.3 area 0
!
router bgp 65000
  neighbor 172.16.0.1 remote-as 65010
  neighbor 172.16.0.1 description edge1
  address-family ipv4
    neighbor 172.16.0.1 activate
    neighbor 172.16.0.1 route-map RM-IN in
!
route-map RM-IN deny 5
  match as-path BLOCK-AS65010
!
route-map RM-IN permit 10
  match ip address prefix-list LOW-PREF
  set local-preference 50
!
route-map RM-IN permit 20
  match ip address prefix-list ALL
!
ip prefix-list ALL seq 5 permit 0.0.0.0/0 le 32
ip prefix-list LOW-PREF seq 5 permit 10.0.0.0/24
!
ip as-path access-list BLOCK-AS65010 permit _65010_
"""

def copy_base(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst)

def write_core1_config(snapshot_dir, content):
    cfg_path = os.path.join(snapshot_dir, "configs", "core1.cfg")
    with open(cfg_path, "w") as f:
        f.write(content)

def main():
    if not os.path.isdir(BASE):
        raise SystemExit(f"No existe {BASE}. Ejecuta primero generar_snapshot_base.py")

    print("Creando snapshot_ref desde snapshot_natkube...")
    copy_base(BASE, REF)
    write_core1_config(REF, CORE1_REF_CFG)

    print("Creando snapshot_candidate desde snapshot_natkube...")
    copy_base(BASE, CAND)
    write_core1_config(CAND, CORE1_CAND_CFG)

    print("Listo: snapshot_ref y snapshot_candidate generados.")

if __name__ == "__main__":
    main()
