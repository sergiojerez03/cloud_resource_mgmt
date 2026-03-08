"""
patterns/observer.py — PATRÓN OBSERVER
"""
from __future__ import annotations
import threading
from abc import ABC, abstractmethod
from utils.logger import log, C, separator

class Observer(ABC):
    @abstractmethod
    def update(self, event: dict) -> None: ...

class Subject(ABC):
    def __init__(self):
        self._observers = []
        self._lock = threading.Lock()

    def subscribe(self, observer):
        with self._lock:
            if observer not in self._observers:
                self._observers.append(observer)

    def unsubscribe(self, observer):
        with self._lock:
            self._observers.remove(observer)

    def notify_observers(self, event: dict):
        with self._lock:
            obs_copy = list(self._observers)
        for obs in obs_copy:
            t = threading.Thread(target=obs.update, args=(event,),
                                 name=f"notify-{obs.__class__.__name__}", daemon=True)
            t.start()

class MonitorService(Observer):
    CPU_THRESHOLD  = 80.0
    MEM_THRESHOLD  = 85.0

    def __init__(self):
        self.metrics = {}
        self.alerts  = []
        self._lock   = threading.Lock()
        log("MonitorService", C.OBSERVER, "Iniciado — umbrales CPU>80% MEM>85%")

    def update(self, event: dict):
        t    = event.get("type", "UNKNOWN")
        node = event.get("node_id", "?")
        if t == "METRICS":
            self._process_metrics(event)
        elif t == "TASK_COMPLETE":
            log("MonitorService", C.OBSERVER,
                f"✔ Tarea completada en {node} | recurso={event.get('resource_id')} duración={event.get('duration_ms')}ms")
        elif t == "TASK_FAILED":
            log("MonitorService", C.OBSERVER, f"✖ Fallo en {node} | error={event.get('error')}")
            self._trigger_alert(node, "TASK_FAILURE", event.get("error", ""))
        elif t == "NODE_READY":
            log("MonitorService", C.OBSERVER, f"⬆ Nodo en línea: {node} | zona={event.get('zone')}")

    def _process_metrics(self, event):
        node = event["node_id"]
        cpu  = event.get("cpu", 0.0)
        mem  = event.get("memory", 0.0)
        with self._lock:
            self.metrics[node] = {"cpu": cpu, "memory": mem}
        icon = "🟢" if cpu < 60 else ("🟡" if cpu < self.CPU_THRESHOLD else "🔴")
        log("MonitorService", C.OBSERVER, f"{icon} Métricas {node} | CPU={cpu:.1f}% MEM={mem:.1f}%")
        if cpu > self.CPU_THRESHOLD:
            self._trigger_alert(node, "HIGH_CPU", f"CPU={cpu:.1f}%")
        if mem > self.MEM_THRESHOLD:
            self._trigger_alert(node, "HIGH_MEMORY", f"MEM={mem:.1f}%")

    def _trigger_alert(self, node_id, alert_type, detail):
        with self._lock:
            self.alerts.append({"node": node_id, "type": alert_type, "detail": detail})
        log("MonitorService", C.ERROR, f"⚠ ALERTA [{alert_type}] nodo={node_id} | {detail}")

    def report(self):
        separator("REPORTE DE MONITOREO")
        with self._lock:
            m = dict(self.metrics)
            a = list(self.alerts)
        log("MonitorService", C.OBSERVER, f"Nodos observados: {len(m)}")
        for node, data in m.items():
            log("MonitorService", C.OBSERVER, f"  {node} → CPU={data['cpu']:.1f}%  MEM={data['memory']:.1f}%")
        log("MonitorService", C.OBSERVER, f"Total alertas generadas: {len(a)}")
        for al in a:
            log("MonitorService", C.ERROR, f"  [{al['type']}] {al['node']} — {al['detail']}")