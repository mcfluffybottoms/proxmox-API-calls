from proxmoxer import ProxmoxAPI
from proxmoxer.tools import Tasks
from create_container import PRETTYPRINT_create_default_container, PRETTYPRINT_delete_default_container, ContainerData
from get_container_info import PRETTYPRINT_allnodes_containers_info, get_containers_info
from nodes_info import NodeAuth
from start_delete_container import PRETTYPRINT_start_container, PRETTYPRINT_stop_container
from ssh_connect import exec_command, exec_commands, get_ssh_connection, read_to_file, write_to_file

class Internet:
    def __init__(self, name, bridge, ip, cidr, gw):
        self.name = name
        self.bridge = bridge
        self.cidr = cidr
        self.ip = ip
        self.gw = gw
    def get_config(self):
        return f"name={self.name},bridge={self.bridge},ip={self.ip}/{self.cidr},gw={self.gw}"

def task5():
    # connection
    node = NodeAuth("192.168.0.113:8006", "root@pam", "12345678", "192.168.0.113")
    connection = ProxmoxAPI(node.proxmox_host, user=node.username, password=node.password, verify_ssl=False)

    # init connection
    
    subnet1 = lambda i: f"name=eth0,bridge=vmbr1,ip=10.0.0.{i}/24,gw=10.0.0.1"
    subnet2 = lambda i: f"name=eth0,bridge=vmbr2,ip=10.0.1.{i}/24,gw=10.0.1.1"
    
    subnet1_containers = [
        ["proxmox1", "101", Internet("eth0", "vmbr1", "10.0.0.3", "24", "10.0.0.1")], 
        ["proxmox1", "102", Internet("eth0", "vmbr1", "10.0.0.4", "24", "10.0.0.1")]
    ]
    subnet2_containers = [
        ["proxmox1", "103", Internet("eth0", "vmbr2", "10.0.1.3", "24", "10.0.1.1")], 
        ["proxmox1", "104", Internet("eth0", "vmbr2", "10.0.1.4", "24", "10.0.1.1")]
    ]

    # TASK 1
    def create_containers():
        # for [node_name, vmid, _] in subnet1_containers + subnet2_containers:
        #    PRETTYPRINT_delete_default_container(connection, node_name, vmid)
        for [node_name, vmid, network] in subnet1_containers + subnet2_containers:
            PRETTYPRINT_create_default_container(connection, node_name, vmid, ContainerData(network.get_config()))
    input("Press Enter to continue...")
    print("------------------- TASK 1 ---------------------")
    create_containers()
    print()

    # TASK 2
    def install_packages():
        client = get_ssh_connection(node)
        nginx_install = ["apt update && apt install -y nginx", "systemctl enable nginx"]
        for [node_name, vmid, _] in subnet1_containers:
            exec_commands(connection, node_name, client, nginx_install, vmid=vmid)
        
        apache_install = ["apt update && apt-get install -y apache2", "systemctl enable apache2"]
        for [node_name, vmid, _] in subnet2_containers:
            exec_commands(connection, node_name, client, apache_install, vmid=vmid)

        sftp_install = ["apt install -y openssh-server", "systemctl enable --now ssh"]
        for [node_name, vmid, _] in subnet1_containers + subnet2_containers:
            exec_commands(connection, node_name, client, sftp_install, vmid=vmid)
        
        
    input("Press Enter to continue...")
    print("------------------- TASK 2 ---------------------")
    install_packages()
    print()        

    # TASK 3
    # def see_subnets(containers):
    #     client = get_ssh_connection(node)
    #     for [node_name, vmid, network] in containers:
    #         input(f"SUBNET http://{network.ip}...")
    #         exec_command(connection, node_name, client, f"curl http://{network.ip}") 
    # input("Press Enter to continue...")

    # print("------------------- TASK 3 ---------------------")
    # see_subnets(subnet1_containers)
    # see_subnets(subnet2_containers)
    # print()

    def exchange_keys(c1, c2):
        input(f"EXCHANGING KEYS")
        client = get_ssh_connection(node)
        
        cmd1 = f"""
            mkdir -p /root/.ssh
            if [ ! -f /root/.ssh/id_ed25519 ]; then
                ssh-keygen -t ed25519 -a 100 -f /root/.ssh/id_ed25519 -N ''
            fi
        """
        
        cmd2 = f"""
            cat /root/.ssh/id_ed25519.pub
        """
        
        cmd3 = lambda pubkey: f"""
            mkdir -p /root/.ssh
            touch /root/.ssh/authorized_keys
            chmod 700 /root/.ssh
            chmod 600 /root/.ssh/authorized_keys
            echo '{pubkey.strip()}' >> /root/.ssh/authorized_keys
            cat /root/.ssh/authorized_keys
        """
        _, _, _ = exec_command(connection, c1[0], client, cmd1, vmid=c1[1])
        _, _, _ = exec_command(connection, c2[0], client, cmd1, vmid=c2[1])
        o1, _, _ = exec_command(connection, c1[0], client, cmd2, vmid=c1[1])
        o2, _, _ = exec_command(connection, c2[0], client, cmd2, vmid=c2[1])
        exec_command(connection, c1[0], client, cmd3(o2), vmid=c1[1])
        exec_command(connection, c2[0], client, cmd3(o1), vmid=c2[1])
    
    # TASK 4
    apache_container = subnet2_containers[0]
    nginx_container = subnet1_containers[0]

    exchange_keys(apache_container, nginx_container)
    exchange_keys(subnet2_containers[1], subnet1_containers[1])
    
    
task5()