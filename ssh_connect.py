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
    
def exec_command(connection, node_name, client, vmid, command, should_start_container=False):
    if should_start_container:
        PRETTYPRINT_start_container(connection, node_name, vmid)

    full_command = f"pct exec {vmid} -- {command}"
    stdin, stdout, stderr = client.exec_command(full_command)

    output = stdout.read().decode('utf-8')
    error = stderr.read().decode('utf-8')
    
    if output:
        print(f"    [Done] {output}")
    if error:
        print(f"    [Error] {error}")
    
    return output, error  
    
def exec_commands(connection, node_name, client, vmid, commands):
    PRETTYPRINT_start_container(connection, node_name, vmid)
    
    for command in commands:
        exec_command(connection, node_name, client, vmid, commands)
        
def write_to_file(client, file):
    sftp = client.open_sftp()
    with sftp.open(file, 'r') as remote_file:
        content = remote_file.read().decode('utf-8')
    sftp.close()
    return content
        
def read_to_file(client, file, data):
    sftp = client.open_sftp()
    with sftp.open(file, 'w') as remote_file:
        remote_file.write(data)
    sftp.close()