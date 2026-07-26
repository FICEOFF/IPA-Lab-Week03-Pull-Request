from netmiko import ConnectHandler
from jinja2 import Environment, FileSystemLoader

KEY_FILE = r"C:\Users\sarin\.ssh\id_rsa"

MGMT_NETWORK = "172.31.140.0"
MGMT_WILDCARD = "0.0.0.15"
LAB306_NETWORK = "192.168.177.0"
LAB306_WILDCARD = "0.0.0.255"

BASE = {
    "device_type": "cisco_ios",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_FILE,
}

S1 = {**BASE, "host": "172.31.140.3"}
R1 = {**BASE, "host": "172.31.140.4"}
R2 = {**BASE, "host": "172.31.140.5"}

env = Environment(
    loader=FileSystemLoader("templates"),
    trim_blocks=True,
    lstrip_blocks=True,
)


def render(template_name, **kwargs):
    template = env.get_template(template_name)
    text = template.render(**kwargs)
    return [line for line in text.splitlines() if line.strip() != ""]


def push(device, commands, label):
    print(f"--- Configuring {label} ---")
    conn = ConnectHandler(**device)
    conn.enable()
    output = conn.send_config_set(commands, read_timeout=30)
    print(output)
    conn.save_config()
    conn.disconnect()
    print(f"{label}: done\n")


def configure_s1():
    commands = render(
        "s1_config.j2",
        vlan_id=101,
        r2_facing_interface="GigabitEthernet0/1",
        cloud_guest_interface="GigabitEthernet1/1",
        mgmt_network=MGMT_NETWORK,
        mgmt_wildcard=MGMT_WILDCARD,
        lab306_network=LAB306_NETWORK,
        lab306_wildcard=LAB306_WILDCARD,
    )
    push(S1, commands, "S1-P")


def configure_r1():
    networks = [
        {"network": "10.140.1.0", "wildcard": "0.0.0.255", "area": 0},
        {"network": "10.140.12.0", "wildcard": "0.0.0.3", "area": 0},
        {"network": "10.140.100.1", "wildcard": "0.0.0.0", "area": 0},
    ]
    commands = render(
        "r1_config.j2",
        vrf_name="control-data",
        ospf_process=1,
        loopback_ip="10.140.100.1",
        networks=networks,
        mgmt_network=MGMT_NETWORK,
        mgmt_wildcard=MGMT_WILDCARD,
        lab306_network=LAB306_NETWORK,
        lab306_wildcard=LAB306_WILDCARD,
    )
    push(R1, commands, "R1-P")


def configure_r2():
    networks = [
        {"network": "10.140.2.0", "wildcard": "0.0.0.255", "area": 0},
        {"network": "10.140.12.0", "wildcard": "0.0.0.3", "area": 0},
        {"network": "10.140.100.2", "wildcard": "0.0.0.0", "area": 0},
    ]
    commands = render(
        "r2_config.j2",
        vrf_name="control-data",
        ospf_process=1,
        loopback_ip="10.140.100.2",
        networks=networks,
        outside_interface="GigabitEthernet0/3",
        inside_interfaces=["GigabitEthernet0/1", "GigabitEthernet0/2"],
        nat_network="10.140.0.0",
        nat_wildcard="0.0.255.255",
        mgmt_network=MGMT_NETWORK,
        mgmt_wildcard=MGMT_WILDCARD,
        lab306_network=LAB306_NETWORK,
        lab306_wildcard=LAB306_WILDCARD,
    )
    push(R2, commands, "R2-P")


if __name__ == "__main__":
    configure_s1()
    configure_r1()
    configure_r2()