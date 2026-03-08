"""
nodes/worker_node.py
"""
from __future__ import annotations
import time, random, threading
from concurrent.futures import ThreadPoolExecutor
from models.resource import Resource, ResourceStatus
from patterns.observer import Subject
from utils.logger import log, C

class WorkerNode(Subject):
    MAX_THREADS      = 3
    METRICS_INTERVAL = 1.5

    def __init__(self, node_id: str, zone: str = "us-east-1a"):
        super().__init__()
        self.node_id    = node_id
        self.zone       = zone
        self.tasks_done = 0
        self.tasks_fail = 0
        self._cpu       = 0.0
        self._mem       = 0.0
        self._active    = True
        self._executor  = ThreadPoolExecutor(max_workers=self.MAX_THREADS,
                                             thread_name_prefix=f"{node_id}-thread")
        self._metrics_thread = threading.Thread(target=self._emit_metrics_loop,
                                                name=f"{node_id}-metrics", daemon=True)
        self._metrics_thread.start()
        self.notify_observers({"type": "NODE_READY", "node_id": self.node_id, "zone": self.zone})
        log("WorkerNode", C.WORKER, f"Nodo {self.node_id} en línea | zona={self.zone} threads={self.MAX_THREADS}")

    def assign_task(self, resource: Resource):
        log("WorkerNode", C.WORKER, f"{self.node_id} acepta tarea → {resource.resource_id} ({resource.resource_type.value})")
        resource.status = ResourceStatus.RUNNING
        self._executor.submit(self._process_task, resource)

    def shutdown(self):
        self._active = False
        self._executor.shutdown(wait=True)
        log("WorkerNode", C.WORKER, f"{self.node_id} apagado | tareas_ok={self.tasks_done} tareas_fail={self.tasks_fail}")

    def _process_task(self, resource: Resource):
        start       = time.time()
        thread_name = threading.current_thread().name
        log("WorkerNode", C.WORKER, f"▶ {thread_name} procesando {resource.resource_id}")
        self._cpu = random.uniform(30, 95)
        self._mem = random.uniform(20, 90)
        resource.cpu_usage    = self._cpu
        resource.memory_usage = self._mem
        work_time = random.uniform(0.5, 2.5)
        if random.random() < 0.10:
            time.sleep(work_time * 0.3)
            resource.status = ResourceStatus.FAILED
            self.tasks_fail += 1
            log("WorkerNode", C.ERROR, f"✖ {thread_name} FALLO en {resource.resource_id}: SimulatedTimeoutError")
            self.notify_observers({"type": "TASK_FAILED", "node_id": self.node_id,
                                   "resource_id": resource.resource_id, "error": "SimulatedTimeoutError"})
            return
        time.sleep(work_time)
        duration_ms = int((time.time() - start) * 1000)
        resource.status = ResourceStatus.IDLE
        self._cpu = random.uniform(5, 30)
        self.tasks_done += 1
        log("WorkerNode", C.WORKER, f"✔ {thread_name} completó {resource.resource_id} en {duration_ms}ms")
        self.notify_observers({"type": "TASK_COMPLETE", "node_id": self.node_id,
                               "resource_id": resource.resource_id, "duration_ms": duration_ms})

    def _emit_metrics_loop(self):
        while self._active:
            self._cpu = max(0, min(100, self._cpu + random.uniform(-5, 5)))
            self._mem = max(0, min(100, self._mem + random.uniform(-3, 3)))
            self.notify_observers({"type": "METRICS", "node_id": self.node_id,
                                   "cpu": self._cpu, "memory": self._mem})
            time.sleep(self.METRICS_INTERVAL)