from proxmoxer import ProxmoxAPI
from nodes_info import NodeAuth

#### UTILS ####

def format_bytes(bytes_value):
    if not bytes_value:
        return "0 B"
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.1f} PB"

def PRETTYPRINT_container_info(c):
    print(f"{c['vmid']} ({c['name']})")
    print(f"    status: {c['status']}")
    print(f"    memory: {format_bytes(c['mem'])}/{format_bytes(c['maxmem'])}")
    print(f"    disk: {format_bytes(c['disk'])}/{format_bytes(c['maxdisk'])}")
    print(f"    cpu: {c['cpu']}/{c['cpus']}")


def PRETTYPRINT_containers_info(containers_info):
    for c in containers_info:
        PRETTYPRINT_container_info(c)

def PRETTYPRINT_allnodes_containers_info(containers):
    for c in containers:
        print(f"node: {c["name"]}")
        print(f"------------")
        PRETTYPRINT_containers_info(c["info"])
        print(f"------------")

#### GET CONTAINER INFO ####

def get_container_info_vmid(connection: ProxmoxAPI, node_name: str, vmid: str):
    request = connection.nodes(node_name).lxc(vmid).status.current.get()
    return request

def get_container_info_node(connection: ProxmoxAPI, node_name: str):
    request = connection.nodes(node_name).lxc.get()

    containers_info = []
    info_to_get = ['vmid', 'name', "status", 'mem', 'maxmem', 'disk', 'maxdisk', 'cpu', 'cpus']
    for c in request:
        container = {}
        for key in info_to_get:
            container[key] = c[key]
        containers_info.append(container)
    return containers_info

def get_containers_info(connection: ProxmoxAPI):
    request = connection.nodes.get()
    
    containers_info = []
    for node in request:
        name = node['node']
        if name == "proxmox2":
            continue;
        info = get_container_info_node(connection, name)
        containers_info.append({
            "name": name,
            "info": info
        })
    return containers_info