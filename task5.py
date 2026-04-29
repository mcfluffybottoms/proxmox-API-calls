from proxmoxer import ProxmoxAPI
from proxmoxer.tools import Tasks
from create_container import PRETTYPRINT_create_default_container, PRETTYPRINT_delete_default_container, ContainerData
from get_container_info import PRETTYPRINT_allnodes_containers_info, get_containers_info
from nodes_info import NodeAuth
from start_delete_container import PRETTYPRINT_start_container, PRETTYPRINT_stop_container
from ssh_connect import exec_command, exec_commands, get_ssh_connection, read_to_file

def task5():
    # connection
    node = NodeAuth("192.168.0.113:8006", "root@pam", "12345678", "192.168.0.113")
    connection = ProxmoxAPI(node.proxmox_host, user=node.username, password=node.password, verify_ssl=False)

    # TASK 1
    PRETTYPRINT_delete_default_container(connection, "proxmox1", "101")
    PRETTYPRINT_delete_default_container(connection, "proxmox1", "102")
    PRETTYPRINT_delete_default_container(connection, "proxmox1", "103")
    PRETTYPRINT_delete_default_container(connection, "proxmox1", "104")

    subnet1 = lambda i: f"name=eth0,bridge=vlan0,ip=192.168.100.{i}/24,gw=192.168.100.1"
    subnet2 = lambda i: f"name=eth0,bridge=vlan1,ip=192.168.101.{i}/24,gw=192.168.101.1"
    PRETTYPRINT_create_default_container(connection, "proxmox1", "101", ContainerData(subnet1(3)))
    PRETTYPRINT_create_default_container(connection, "proxmox1", "102", ContainerData(subnet1(4)))
    PRETTYPRINT_create_default_container(connection, "proxmox1", "103", ContainerData(subnet2(3)))
    PRETTYPRINT_create_default_container(connection, "proxmox1", "104", ContainerData(subnet2(4)))

    subnet1_containers = [["proxmox1", "101"], ["proxmox1", "102"]]
    subnet2_containers = [["proxmox1", "103"], ["proxmox1", "104"]]

    # TASK 2
    client = get_ssh_connection(node)
    
    nginx_install = ["apt update && apt install -y nginx", "systemctl start nginx"]
    for [node_name, vmid] in subnet1_containers:
        exec_commands(connection, node_name, client, vmid, nginx_install)
    
    apache_install = ["apt update && apt install -y apache2", "systemctl start apache2"]
    for [node_name, vmid] in subnet2_containers:
        exec_commands(connection, node_name, client, vmid, apache_install)

    sftp_install = ["apt install -y openssh-server", "systemctl enable --now ssh"]
    for [node_name, vmid] in zip(subnet1_containers, subnet2_containers):
        exec_commands(connection, node_name, client, vmid, sftp_install)
    
    # TASK 3
    print("DEFAULT ANSWER: ")
    exec_command(connection, node_name, client, "101", "curl http://192.168.100.3") 
    read_to_file(client, file="/var/www/html/index.html", data="<h1>какой-то ваш текст</h1>")
    exec_command(connection, node_name, client, "101", "curl http://192.168.100.3")
    
    
    
    
    
task5()