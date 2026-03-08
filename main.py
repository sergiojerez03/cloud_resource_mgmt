"""
main.py — Punto de entrada del sistema
"""
import time, threading, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from patterns.mediator import ResourceManager
from patterns.proxy    import APIGateway
from nodes.worker_node import WorkerNode
from utils.logger      import header, separator, log, C

WORKER_CONFIGS = [
    {"node_id": "worker-node-01", "zone": "us-east-1a"},
    {"node_id": "worker-node-02", "zone": "us-east-1b"},
    {"node_id": "worker-node-03", "zone": "eu-west-1a"},
]

REQUESTS = [
    ("token-alice",   "vm",      {"vcpus": 4,  "ram_gb": 8,   "region": "us-east-1"}),
    ("token-bob",     "storage", {"capacity_gb": 500, "storage_class": "ARCHIVE"}),
    ("token-carol",   "network", {"bandwidth_mbps": 10000, "vpc_id": "vpc-prod"}),
    ("token-alice",   "vm",      {"vcpus": 2,  "ram_gb": 4,   "region": "eu-west-1"}),
    ("token-svc-01",  "storage", {"capacity_gb": 100}),
    ("token-bob",     "vm",      {"vcpus": 8,  "ram_gb": 16}),
    ("token-carol",   "network", {}),
    ("token-alice",   "vm",      {}),
    ("token-INVALID", "vm",      {}),   # HTTP 401
    ("token-alice",   "vm",      {}),   # rate limit
]

def _single_request(gateway, token, rtype, kwargs, req_num):
    response = gateway.request(token, rtype, **kwargs)
    code     = response.get("status_code")
    icon     = "✔" if code == 201 else "✖"
    color    = C.GREEN if code == 201 else C.RED
    log("ClientApp", color,
        f"{icon} REQ#{req_num:02d} → HTTP {code} | "
        f"{response.get('resource_id', response.get('error', ''))}")

def run_concurrent_requests(gateway, requests):
    threads = []
    for i, (token, rtype, kwargs) in enumerate(requests):
        t = threading.Thread(target=_single_request,
                             args=(gateway, token, rtype, kwargs, i+1),
                             name=f"client-req-{i+1:02d}", daemon=True)
        threads.append(t)
    for t in threads:
        t.start()
        time.sleep(0.2)
    for t in threads:
        t.join(timeout=10)

def main():
    header("SISTEMA DE GESTIÓN DE RECURSOS EN LA NUBE")
    header("Proxy · Mediator · Factory Method · Observer")

    separator("FASE 1 — INICIALIZACIÓN")
    manager = ResourceManager()
    workers = []
    for cfg in WORKER_CONFIGS:
        w = WorkerNode(**cfg)
        manager.register_worker(w)
        workers.append(w)
    gateway = APIGateway(manager, rate_limit=5, window_secs=15.0)
    time.sleep(0.5)

    separator("FASE 2 — SOLICITUDES CONCURRENTES")
    log("Simulation", C.SYSTEM, f"Enviando {len(REQUESTS)} solicitudes en paralelo...")
    run_concurrent_requests(gateway, REQUESTS)

    separator("FASE 3 — PROCESANDO TAREAS")
    time.sleep(4.0)

    separator("FASE 4 — REPORTES FINALES")
    manager.print_state_summary()
    gateway.audit_summary()
    manager.get_monitor().report()

    manager.shutdown_all()
    separator("SIMULACIÓN COMPLETADA ✔")

if __name__ == "__main__":
    main()