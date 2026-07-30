
import re
from netmiko import ConnectHandler

# R2's outside/DHCP interface is a fixed special case, not CDP-discoverable
WAN_INTERFACES = {
    "R2-P": {"GigabitEthernet0/3"},
}


def normalize_to_full_name(name):
    name = name.strip()

    match = re.match(r"^Gig\w*\s*(\d.*)$", name)
    if match:
        return "GigabitEthernet" + match.group(1)

    if re.match(r"^\d", name):
        return "GigabitEthernet" + name

    return name


def shorten_interface(name):
    """GigabitEthernet0/2 -> G0/2"""
    return re.sub(r"GigabitEthernet", "G", name)


def get_cdp_neighbors(conn):
    return conn.send_command("show cdp neighbors", use_textfsm=True)


def build_neighbor_map(cdp_entries):
    neighbor_map = {}
    for entry in cdp_entries:
        raw_local = entry.get("local_interface") or entry.get("local_port")
        raw_remote = entry.get("neighbor_interface") or entry.get("neighbor_port")
        remote_name = entry.get("neighbor_name") or entry.get("neighbor")

        if not raw_local or not raw_remote or not remote_name:
            continue

        local_intf = normalize_to_full_name(raw_local)
        remote_intf_full = normalize_to_full_name(raw_remote)

        # Strip domain suffix if CDP reports one, e.g. "R2-P.ipa.com" -> "R2-P"
        remote_name = remote_name.split(".")[0]

        neighbor_map[local_intf] = (remote_name, shorten_interface(remote_intf_full))
    return neighbor_map


def compute_description(device_name, local_intf, neighbor_map):
    if local_intf in WAN_INTERFACES.get(device_name, set()):
        return "Connect to WAN"
    if local_intf in neighbor_map:
        remote_name, remote_intf = neighbor_map[local_intf]
        return f"Connect to {remote_intf} of {remote_name}"
    return "Connect to PC"


def get_control_data_interfaces(device_name):
    """
    Interfaces on the control-data plane for each device that need a description.
    """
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