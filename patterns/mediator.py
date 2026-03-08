"""
patterns/mediator.py — PATRÓN MEDIATOR
"""
from __future__ import annotations
import threading, itertools
from models.resource import Resource, ResourceType, ResourceStatus
from patterns.factory import ResourceFactory
from patterns.observer import MonitorService
from nodes.worker_node import WorkerNode
from nodes.state_repository import StateRepository
from utils.logger import log, C, separator

class ResourceManager:
    def __init__(self):
        self._factory    = ResourceFactory()
        self._repository = StateRepository()
        self._monitor    = MonitorService()
        self._workers    = []
        self._rr_counter = itertools.cycle([])
        self._lock       = threading.Lock()
        log("ResourceManager", C.MEDIATOR, "ResourceManager (Mediator) inicializado")

    def register_worker(self, worker: WorkerNode):
        with self._lock:
            self._workers.append(worker)
            worker.subscribe(self._monitor)
            self._rr_counter = itertools.cycle(self._workers)
        log("ResourceManager", C.MEDIATOR,
            f"Worker registrado: {worker.node_id} | total_workers={len(self._workers)}")

    def provision_resource(self, owner, resource_type, **kwargs):
        log("ResourceManager", C.MEDIATOR, f"Aprovisionando {resource_type.value} para '{owner}'...")
        resource = ResourceFactory.create_resource(resource_type, owner, **kwargs)
        self._repository.save(resource)
        worker = self._select_worker()
        if worker is None:
            resource.status = ResourceStatus.FAILED
            return None
        log("ResourceManager", C.MEDIATOR,
            f"Worker seleccionado → {worker.node_id} (Round-Robin) para {resource.resource_id}")
        worker.assign_task(resource)
        return resource

    def shutdown_all(self):
        separator("SHUTDOWN")
        with self._lock:
            for w in self._workers:
                w.shutdown()
        log("ResourceManager", C.MEDIATOR, "Todos los Workers apagados.")

    def print_state_summary(self):
        separator("ESTADO DEL SISTEMA")
        s = self._repository.summary()
        log("ResourceManager", C.MEDIATOR, f"Total recursos: {s['total']}")
        log("ResourceManager", C.MEDIATOR, f"Por estado:  {s['by_status']}")
        log("ResourceManager", C.MEDIATOR, f"Por tipo:    {s['by_type']}")

    def get_monitor(self):
        return self._monitor

    def _select_worker(self):
        with self._lock:
            if not self._workers:
                return None
            return next(self._rr_counter)