from proxmoxer import ProxmoxAPI

from utils import basic_blocking_task_status

TIMEOUT = 2 # seconds

#### START / STOP CONTAINER ####

def get_container_status(connection: ProxmoxAPI, node_name: str, vmid: str):
    request = connection.nodes(node_name).lxc(vmid).status.current.get()
    return request["status"]

def start_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    status = get_container_status(connection, node_name, vmid)

    if status == "running":
        return { "starting": False, "exitstatus": "Error: already started." }

    upid = connection.nodes(node_name).lxc(vmid).status.start.post()
    exitstatus = basic_blocking_task_status(connection, node_name, upid)
    return { "starting": True, "exitstatus": exitstatus }

def stop_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    status = get_container_status(connection, node_name, vmid)

    if status == "stopped":
        return { "starting": False, "exitstatus": "Error: already stopped." }

    upid = connection.nodes(node_name).lxc(vmid).status.stop.post()
    exitstatus = basic_blocking_task_status(connection, node_name, upid)
    return { "starting": True, "exitstatus": exitstatus }

#### PRETTYPRINT ####

def PRETTYPRINT_start_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    print(f"START {vmid}")
    request = start_container(connection, node_name, vmid)
    if not request["starting"]:
        print(f"    Container {vmid} already started.")
        return
    else:
        print(f"    Container start finished with exit status {request["exitstatus"]}.")
    return  request

def PRETTYPRINT_stop_container(connection: ProxmoxAPI, node_name: str, vmid: str):
    print(f"STOP {vmid}")
    request = stop_container(connection, node_name, vmid)
    if not request["starting"]:
        print(f"    Container {vmid} already stopped.")
        return
    else:
        print(f"    Container stop finished with exit status {request["exitstatus"]}.")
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