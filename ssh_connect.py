from create_container import PRETTYPRINT_delete_default_container, ContainerData
from get_container_info import get_containers_info
from nodes_info import NodeAuth
from start_delete_container import PRETTYPRINT_start_container, PRETTYPRINT_stop_container
import paramiko

def get_ssh_connection(node: NodeAuth):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        hostname=node.ip,
        port=22,
        username="root",
        password=node.password
    )
    return client

def get_ssh_connection_container(node: NodeAuth):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(
        hostname=node.ip,
        port=22,
        username="root",
        password=node.password
    )
    return client
    
def exec_command(connection, node_name, client, command, should_start_container=False, vmid=-1):
    if should_start_container and vmid != -1:
        PRETTYPRINT_start_container(connection, node_name, vmid)
        
    print(f">>> {command}")

    if vmid == -1:
        full_command = f"bash -lc \"{command}\""
    else:
        full_command = f"pct exec {vmid} -- bash -lc \"{command}\""
    stdin, stdout, stderr = client.exec_command(full_command)

    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    exit_status = stdout.channel.recv_exit_status()

    if exit_status == 0:
        if output:
            print(f"    [Done] {output}")
    else:
        print(f"    [Error] Exit status {exit_status}")
        if error:
            print(f"    [Error] {error}")
        if output:
            print(f"    [Output] {output}")

    return output, error, exit_status 
    
def exec_commands(connection, node_name, client, commands, vmid):
    if vmid != -1: 
        PRETTYPRINT_start_container(connection, node_name, vmid)
    for command in commands:
        exec_command(connection, node_name, client, command, False, vmid)

def read_to_file(client, file):
    sftp = client.open_sftp()
    with sftp.open(file, 'r') as remote_file:
        content = remote_file.read().decode('utf-8')
    sftp.close()
    return content
        
def write_to_file(client, file, data):
    sftp = client.open_sftp()
    with sftp.open(file, 'w') as remote_file:
        remote_file.write(data)
    sftp.close()