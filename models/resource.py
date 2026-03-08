"""
models/resource.py
"""
import uuid
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

class ResourceType(Enum):
    VM      = "VirtualMachine"
    STORAGE = "StorageBucket"
    NETWORK = "NetworkInterface"

class ResourceStatus(Enum):
    PENDING    = "PENDING"
    RUNNING    = "RUNNING"
    IDLE       = "IDLE"
    TERMINATED = "TERMINATED"
    FAILED     = "FAILED"

@dataclass
class Resource:
    resource_type  : ResourceType
    owner          : str
    resource_id    : str           = field(default_factory=lambda: str(uuid.uuid4())[:8].upper())
    status         : ResourceStatus = ResourceStatus.PENDING
    created_at     : datetime      = field(default_factory=datetime.now)
    cpu_usage      : float         = 0.0
    memory_usage   : float         = 0.0
    metadata       : dict          = field(default_factory=dict)

    def __str__(self):
        return (f"[{self.resource_type.value}] id={self.resource_id} "
                f"owner={self.owner} status={self.status.value} "
                f"cpu={self.cpu_usage:.1f}%")

@dataclass
class VMResource(Resource):
    vcpus     : int = 2
    ram_gb    : int = 4
    disk_gb   : int = 50
    region    : str = "us-east-1"

@dataclass
class StorageResource(Resource):
    capacity_gb   : int = 100
    storage_class : str = "STANDARD"
    region        : str = "us-east-1"

@dataclass
class NetworkResource(Resource):
    bandwidth_mbps : int = 1000
    vpc_id         : str = "vpc-default"
    subnet_cidr    : str = "10.0.0.0/24"