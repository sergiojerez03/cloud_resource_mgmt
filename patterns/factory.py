"""
patterns/factory.py — PATRÓN FACTORY METHOD
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from models.resource import Resource, ResourceType, VMResource, StorageResource, NetworkResource
from utils.logger import log, C

class ResourceCreator(ABC):
    @abstractmethod
    def factory_method(self, owner: str, **kwargs) -> Resource: ...

    def create(self, owner: str, **kwargs) -> Resource:
        resource = self.factory_method(owner, **kwargs)
        log("ResourceFactory", C.FACTORY, f"Recurso creado → {resource}")
        return resource

class VMCreator(ResourceCreator):
    def factory_method(self, owner, **kwargs):
        return VMResource(resource_type=ResourceType.VM, owner=owner,
                          vcpus=kwargs.get("vcpus", 2), ram_gb=kwargs.get("ram_gb", 4),
                          disk_gb=kwargs.get("disk_gb", 50), region=kwargs.get("region", "us-east-1"))

class StorageCreator(ResourceCreator):
    def factory_method(self, owner, **kwargs):
        return StorageResource(resource_type=ResourceType.STORAGE, owner=owner,
                               capacity_gb=kwargs.get("capacity_gb", 100),
                               storage_class=kwargs.get("storage_class", "STANDARD"),
                               region=kwargs.get("region", "us-east-1"))

class NetworkCreator(ResourceCreator):
    def factory_method(self, owner, **kwargs):
        return NetworkResource(resource_type=ResourceType.NETWORK, owner=owner,
                               bandwidth_mbps=kwargs.get("bandwidth_mbps", 1000),
                               vpc_id=kwargs.get("vpc_id", "vpc-default"),
                               subnet_cidr=kwargs.get("subnet_cidr", "10.0.2.0/24"))

class ResourceFactory:
    _creators = {
        ResourceType.VM      : VMCreator(),
        ResourceType.STORAGE : StorageCreator(),
        ResourceType.NETWORK : NetworkCreator(),
    }

    @classmethod
    def create_resource(cls, resource_type, owner, **kwargs):
        creator = cls._creators.get(resource_type)
        if creator is None:
            raise ValueError(f"Tipo de recurso desconocido: {resource_type}")
        return creator.create(owner, **kwargs)