import re
from netmiko import ConnectHandler

WAN_INTERFACES = {
    "R2-P": {"GigabitEthernet0/3"},
}

def shorten_interface(name):
    return re.sub(r"GigabitEthernet", "G", name)

def get_cdp_neighbors(conn):
    return conn.send_command("show cdp neighbors detail", use_textfsm=True)

def build_neighbor_map(cdp_entries):
    neighbor_map = {}
    for entry in cdp_entries:
        local_intf = entry.get("local_interface") or entry.get("local_port")
        remote_intf = entry.get("neighbor_interface") or entry.get("neighbor_port")
        remote_name = entry.get("neighbor_name") or entry.get("neighbor")

        if not local_intf or not remote_intf or not remote_name:
            continue

        remote_name = remote_name.split(".")[0]

        neighbor_map[local_intf] = (remote_name, shorten_interface(remote_intf))
    return neighbor_map

def compute_description(device_name, local_intf, neighbor_map):
    if local_intf in WAN_INTERFACES.get(device_name, set()):
        return "Connect to WAN"
    if local_intf in neighbor_map:
        remote_name, remote_intf = neighbor_map[local_intf]
        return f"Connect to {remote_intf} of {remote_name}"
    return "Connect to PC"

def get_control_data_interfaces(device_name):
    mapping = {
        "R1-P": ["GigabitEthernet0/1", "GigabitEthernet0/2"],
        "R2-P": ["GigabitEthernet0/1", "GigabitEthernet0/2", "GigabitEthernet0/3"],
        "S1-P": ["GigabitEthernet0/1", "GigabitEthernet1/1"],
    }
    return mapping.get(device_name, [])

def configure_descriptions(device, device_name):
    conn = ConnectHandler(**device)

    cdp_entries = get_cdp_neighbors(conn)
    neighbor_map = build_neighbor_map(cdp_entries)

    applied = {}
    commands = []
    for intf in get_control_data_interfaces(device_name):
        description = compute_description(device_name, intf, neighbor_map)
        applied[intf] = description
        commands.append(f"interface {intf}")
        commands.append(f" description {description}")
        commands.append("exit")

    conn.send_config_set(commands, read_timeout=30)
    conn.save_config()
    conn.disconnect()

    return applied

if __name__ == "__main__":
    KEY_FILE = r"C:\Users\sarin\.ssh\id_rsa"
    BASE = {
        "device_type": "cisco_ios",
        "username": "admin",
        "use_keys": True,
        "key_file": KEY_FILE,
    }
    DEVICES = {
        "R1-P": {**BASE, "host": "172.31.140.4"},
        "R2-P": {**BASE, "host": "172.31.140.5"},
        "S1-P": {**BASE, "host": "172.31.140.3"},
    }
    for name, dev in DEVICES.items():
        result = configure_descriptions(dev, name)
        print(f"{name}: {result}")