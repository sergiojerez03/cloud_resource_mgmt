"""
nodes/state_repository.py
"""
import threading
from models.resource import Resource, ResourceStatus
from utils.logger import log, C

class StateRepository:
    def __init__(self):
        self._store = {}
        self._lock  = threading.RLock()
        log("StateRepository", C.BLUE, "Base de datos de estado inicializada")

    def save(self, resource):
        with self._lock:
            self._store[resource.resource_id] = resource
        log("StateRepository", C.BLUE,
            f"Guardado → {resource.resource_id} [{resource.resource_type.value}] status={resource.status.value}")

    def get(self, resource_id):
        with self._lock:
            return self._store.get(resource_id)

    def update_status(self, resource_id, status):
        with self._lock:
            if resource_id in self._store:
                self._store[resource_id].status = status

    def list_all(self):
        with self._lock:
            return list(self._store.values())

    def summary(self):
        with self._lock:
            total     = len(self._store)
            by_status = {}
            by_type   = {}
            for r in self._store.values():
                by_status[r.status.value] = by_status.get(r.status.value, 0) + 1
                by_type[r.resource_type.value] = by_type.get(r.resource_type.value, 0) + 1
        return {"total": total, "by_status": by_status, "by_type": by_type}