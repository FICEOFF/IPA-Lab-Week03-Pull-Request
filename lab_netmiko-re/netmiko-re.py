import re
from netmiko import ConnectHandler

KEY_FILE = r"C:\Users\sarin\.ssh\id_rsa"

BASE = {
    "device_type": "cisco_ios",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_FILE,
}

ROUTERS = {
    "R1-P": {**BASE, "host": "172.31.140.4"},
    "R2-P": {**BASE, "host": "172.31.140.5"},
}

INTERFACE_PATTERN = re.compile(r"^(\S+)\s+(\S+)\s+\S+\s+\S+\s+up\s+up\s*$", re.MULTILINE)
UPTIME_PATTERN = re.compile(r"uptime is (.+)")

def get_active_interfaces(output):
    return INTERFACE_PATTERN.findall(output)

def get_uptime(output):
    match = UPTIME_PATTERN.search(output)
    return match.group(1) if match else "unknown"

def check_router(name, device):
    print(f"=== {name} ===")
    conn = ConnectHandler(**device)
    intf_output = conn.send_command("sh ip int b")
    version_output = conn.send_command("sh version")
    active_interfaces = get_active_interfaces(intf_output)
    uptime = get_uptime(version_output)
    print(f"Uptime: {uptime}")
    print("Active interfaces:")
    if active_interfaces:
        for name_, ip in active_interfaces:
            print(f"    {name_:<25} {ip}")
    else:
        print("  (none found)")
    print()
    conn.disconnect()

def main():
    valid_devices = list(ROUTERS.keys())
    options_str = " / ".join(valid_devices) + " / ALL"
    choice = input(f"Select Your Devices ({options_str}): ").strip().upper()
    if choice == "ALL":
        for name, device in ROUTERS.items():
            check_router(name, device)
    elif choice in ROUTERS:
        check_router(choice, ROUTERS[choice])
    else:
        print(f"Invalid selection: '{choice}'. Exiting program.")

if __name__ == "__main__":
    main()
