from proxmoxer import ProxmoxAPI
from proxmoxer.tools import Tasks
from get_container_info import get_containers_info
from nodes_info import NodeAuth
from utils import basic_blocking_task_status, get_all_vmids


TIMEOUT = 1000.0
#### CREATE CONTAINER ####

def create_default_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    vmids = get_all_vmids(connection)

    if vmid in vmids:
        return { "starting": False }

    upid = connection.nodes(node_name).lxc.create(
        vmid=vmid,
        ostemplate="local:vztmpl/ubuntu-24.04-standard_24.04-2_amd64.tar.zst",
        storage="local-lvm",
        rootfs="local-lvm:8",
        password="12345678",
        memory=512,
        swap=512,
        net0="name=eth0,bridge=vmbr1,ip=10.0.0.3/24,gw=10.0.0.1"
    )
    Tasks.blocking_status(connection, upid, timeout=TIMEOUT)

    return { "starting": True }

def delete_default_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    vmids = get_all_vmids(connection)

    if not vmid in vmids:
        return { "starting": False }
    upid = connection.nodes(node_name).lxc(vmid).delete()
    Tasks.blocking_status(connection, upid, timeout=TIMEOUT)

    return { "starting": True }

#### PRETTYPRINT ####

def PRETTYPRINT_create_default_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    print(f"CREATE {vmid}")
    request = create_default_container(connection, node_name, vmid)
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