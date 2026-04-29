class NodeAuth:
    def __init__(self, host, username, password, ip):
        self.proxmox_host = host
        self.username = username
        self.password = password
        self.ip = ip
