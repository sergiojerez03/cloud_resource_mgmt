"""
patterns/proxy.py — PATRÓN PROXY
"""
from __future__ import annotations
import time, threading
from collections import defaultdict
from models.resource import ResourceType
from patterns.mediator import ResourceManager
from utils.logger import log, C

VALID_TOKENS = {
    "token-alice"  : "alice",
    "token-bob"    : "bob",
    "token-carol"  : "carol",
    "token-svc-01" : "service-account-01",
}

class APIGateway:
    def __init__(self, manager: ResourceManager, rate_limit=5, window_secs=10.0):
        self._manager    = manager
        self._rate_limit = rate_limit
        self._window     = window_secs
        self._req_counts = defaultdict(list)
        self._lock       = threading.Lock()
        self._audit_log  = []
        log("APIGateway", C.PROXY, f"Proxy activo | rate_limit={rate_limit}req/{window_secs}s")

    def request(self, token, resource_type, **kwargs):
        owner = self._authenticate(token)
        if owner is None:
            return self._error(401, "Token inválido o expirado")
        if not self._check_rate_limit(owner):
            return self._error(429, f"Rate limit superado ({self._rate_limit} req/{self._window}s)")
        res_type = self._parse_resource_type(resource_type)
        if res_type is None:
            return self._error(400, f"Tipo de recurso inválido: {resource_type}")
        log("APIGateway", C.PROXY, f"Solicitud autorizada | owner={owner} type={resource_type}")
        resource = self._manager.provision_resource(owner, res_type, **kwargs)
        if resource is None:
            return self._error(503, "Sin capacidad disponible")
        self._audit(owner, resource_type, resource.resource_id, 201)
        return {"status_code": 201, "message": "Resource provisioned",
                "resource_id": resource.resource_id, "owner": owner,
                "type": resource.resource_type.value}

    def _authenticate(self, token):
        owner = VALID_TOKENS.get(token)
        if owner:
            log("APIGateway", C.PROXY, f"✔ JWT válido → owner={owner}")
        else:
            log("APIGateway", C.ERROR, f"✖ JWT inválido → token={token[:12]}...")
        return owner

    def _check_rate_limit(self, owner):
        now = time.time()
        with self._lock:
            self._req_counts[owner] = [t for t in self._req_counts[owner] if now - t < self._window]
            if len(self._req_counts[owner]) >= self._rate_limit:
                log("APIGateway", C.ERROR,
                    f"✖ Rate limit alcanzado para '{owner}' ({len(self._req_counts[owner])}/{self._rate_limit})")
                return False
            self._req_counts[owner].append(now)
        return True

    @staticmethod
    def _parse_resource_type(name):
        return {"vm": ResourceType.VM, "storage": ResourceType.STORAGE,
                "network": ResourceType.NETWORK}.get(name.lower())

    def _error(self, code, msg):
        log("APIGateway", C.ERROR, f"Error {code}: {msg}")
        self._audit("?", "?", "?", code)
        return {"status_code": code, "error": msg}

    def _audit(self, owner, res_type, resource_id, status_code):
        with self._lock:
            self._audit_log.append({"ts": time.time(), "owner": owner,
                                    "type": res_type, "resource_id": resource_id, "code": status_code})

    def audit_summary(self):
        from utils.logger import separator
        separator("AUDITORÍA DEL GATEWAY")
        with self._lock:
            lc = list(self._audit_log)
        success = sum(1 for e in lc if e["code"] < 400)
        log("APIGateway", C.PROXY,
            f"Total solicitudes: {len(lc)} | éxito={success} errores={len(lc)-success}")