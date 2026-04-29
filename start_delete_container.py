from proxmoxer import ProxmoxAPI
from proxmoxer.tools import Tasks
from utils import basic_blocking_task_status

TIMEOUT = 1000.0

#### START / STOP CONTAINER ####

def get_container_status(connection: ProxmoxAPI, node_name: str, vmid: str):
    request = connection.nodes(node_name).lxc(vmid).status.current.get()
    return request["status"]

def start_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    status = get_container_status(connection, node_name, vmid)

    if status == "running":
        return { "starting": False, "exitstatus": "Error: already started." }

    upid = connection.nodes(node_name).lxc(vmid).status.start.post()
    Tasks.blocking_status(connection, upid, timeout=TIMEOUT)
    return { "starting": True }

def stop_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    status = get_container_status(connection, node_name, vmid)

    if status == "stopped":
        return { "starting": False, "exitstatus": "Error: already stopped." }

    upid = connection.nodes(node_name).lxc(vmid).status.stop.post()
    Tasks.blocking_status(connection, upid, timeout=TIMEOUT)
    return { "starting": True }

#### PRETTYPRINT ####

def PRETTYPRINT_start_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    print(f"START {vmid}")
    request = start_container(connection, node_name, vmid)
    if not request["starting"]:
        print(f"    Container {vmid} already started.")
        return
    else:
        print(f"    Container start finished.")
    return  request

def PRETTYPRINT_stop_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    print(f"STOP {vmid}")
    request = stop_container(connection, node_name, vmid)
    if not request["starting"]:
        print(f"    Container {vmid} already stopped.")
        return
    else:
        print(f"    Container stop finished.")
    return  request

#### START / STOP ALL CONTAINERS ####

def PRETTYPRINT_start_all_containers(connection: ProxmoxAPI, node_names: list[str]):
    for node_name in node_names:
        containers = connection.nodes(node_name).lxc.get()
        for container in containers:
            PRETTYPRINT_start_container(connection, node_name, container["vmid"])

def PRETTYPRINT_stop_all_containers(connection: ProxmoxAPI, node_names: list[str]):
    for node_name in node_names:
        containers = connection.nodes(node_name).lxc.get()
        for container in containers:
            PRETTYPRINT_stop_container(connection, node_name, container["vmid"])