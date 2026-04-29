from proxmoxer import ProxmoxAPI
from proxmoxer.tools import Tasks
from get_container_info import get_containers_info
from nodes_info import NodeAuth
from utils import basic_blocking_task_status, get_all_vmids
from start_delete_container import PRETTYPRINT_start_container, stop_container

TIMEOUT = 1000.0
class ContainerData:
    def __init__(self, net_info: str):
        self.ostemplate = "local:vztmpl/ubuntu-24.04-standard_24.04-2_amd64.tar.zst"
        self.storage = "local-lvm"
        self.rootfs = "local-lvm:8"
        self.password="12345678"
        self.memory=512
        self.swap=512
        self.net0=net_info


#### CREATE CONTAINER ####

def create_default_container(connection: ProxmoxAPI, node_name: str, vmid: str, data: ContainerData):
    vmids = get_all_vmids(connection)

    if vmid in vmids:
        return { "starting": False }

    upid = connection.nodes(node_name).lxc.create(
        vmid=vmid,
        ostemplate=data.ostemplate,
        storage=data.storage,
        rootfs=data.rootfs,
        password=data.password,
        memory=data.memory,
        swap=data.swap,
        net0=data.net0
    )
    Tasks.blocking_status(connection, upid, timeout=TIMEOUT)

    return { "starting": True }

def delete_default_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    vmids = get_all_vmids(connection)
    if not vmid in vmids:
        return { "starting": False }
    stop_container(connection, node_name, vmid)
    upid = connection.nodes(node_name).lxc(vmid).delete()
    Tasks.blocking_status(connection, upid, timeout=TIMEOUT)

    return { "starting": True }

#### PRETTYPRINT ####

def PRETTYPRINT_create_default_container(connection: ProxmoxAPI, node_name: str, vmid: str, data: ContainerData):
    print(f"CREATE {vmid}")
    request = create_default_container(connection, node_name, vmid, data)
    if not request["starting"]:
        print(f"    Container {vmid} already exists.")
        return
    return  request

def PRETTYPRINT_delete_default_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    print(f"DELETE {vmid}")
    request = delete_default_container(connection, node_name, vmid)
    if not request["starting"]:
        print(f"    Container {vmid} does not exist.")
        return
    return  request