from proxmoxer import ProxmoxAPI
from proxmoxer.tools import Tasks
from create_container import PRETTYPRINT_create_default_container, PRETTYPRINT_delete_default_container
from get_container_info import PRETTYPRINT_allnodes_containers_info, get_containers_info
from nodes_info import NodeAuth
from start_delete_container import PRETTYPRINT_start_container, PRETTYPRINT_stop_container

def task4():
    # connection
    node = NodeAuth("192.168.0.18:8006", "root@pam", "12345678", "192.168.0.18")
    connection = ProxmoxAPI(node.proxmox_host, user=node.username, password=node.password, verify_ssl=False)

    # # TASK 1
    containers = get_containers_info(connection)
    PRETTYPRINT_allnodes_containers_info(containers)

    # # TASK 2
    PRETTYPRINT_start_container(connection, "proxmox3", "101")
    PRETTYPRINT_start_container(connection, "proxmox3", "101")
    PRETTYPRINT_stop_container(connection, "proxmox3", "101")
    PRETTYPRINT_stop_container(connection, "proxmox3", "101")

    # TASK 3
    PRETTYPRINT_create_default_container(connection, "proxmox3", "107")
    PRETTYPRINT_create_default_container(connection, "proxmox3", "107")
    PRETTYPRINT_delete_default_container(connection, "proxmox3", "107")
    PRETTYPRINT_delete_default_container(connection, "proxmox3", "107")
