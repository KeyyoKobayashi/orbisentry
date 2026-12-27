from pydantic import BaseModel

class OperatingSystem(BaseModel):
    id: str
    name: str
    pretty_name: str
    version: str | None
    version_id: str | None
    id_like: str | None
    kernel: str
    architecture: str
    hostname: str
    boot_time: float
    boot_id: str | None

class CPU(BaseModel):
    model: str | None
    percent: float
    cores: int | None
    threads: int | None
    temperature: float | None

class Memory(BaseModel):
    total: int
    available: int
    percent: float

class Swap(BaseModel):
    total: int
    percent: float

class Disk(BaseModel):
    device: str
    mount: str
    filesystem: str
    total: int
    used: int
    free: int
    percent: float

class NetworkInterface(BaseModel):
    name: str
    up: bool | None
    addresses: list[str]
    sent: int | None
    received: int | None
    sent_per_second: float | None = None
    received_per_second: float | None = None

class Snapshot(BaseModel):
    timestamp: float
    os: OperatingSystem
    cpu: CPU
    memory: Memory
    swap: Swap
    disks: list[Disk]
    network: list[NetworkInterface]

class Container(BaseModel):
    id: str
    name: str
    image: str
    state: str
    status: str
    ports: str
    project: str | None = None

class Inventory(BaseModel):
    available: bool
    reason: str | None
    containers: list[Container]
