from get_container_info import get_containers_info
from proxmoxer import ProxmoxAPI

def get_all_vmids(connection: ProxmoxAPI):
    nodes = get_containers_info(connection)
    vmids = []
    for node in nodes:
        for container in node["info"]:
            vmids.append(str(container["vmid"]))
    return vmids

def basic_blocking_task_status(connection: ProxmoxAPI, node_name: str, upid: str):
    data = { "status" : "stopped" }
    while (data["status"] != "stopped"):
        data = connection.nodes(node_name).tasks(upid).status.get()
    return data["status"]
