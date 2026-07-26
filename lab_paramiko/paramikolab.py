"""
paramikolab.py
SSH into R0-R2 and S0-S1 using public-key authentication only (no password).
"""

import paramiko

# Management IPs (group Y = 140)
DEVICES = {
    "R0": "172.31.140.1",
    "S0": "172.31.140.2",
    "S1": "172.31.140.3",
    "R1": "172.31.140.4",
    "R2": "172.31.140.5",
}

USERNAME = "admin"
PRIVATE_KEY_PATH = r"C:\Users\sarin\.ssh\id_rsa"


def check_device(name, ip, pkey):
    print(f"--- {name} ({ip}) ---")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            hostname=ip,
            username=USERNAME,
            pkey=pkey,
            look_for_keys=False,
            allow_agent=False,
            timeout=10,
        )
        stdin, stdout, stderr = client.exec_command("show clock")
        output = stdout.read().decode().strip()
        print(output)
        print(f"{name}: SSH public-key login OK\n")
    except paramiko.AuthenticationException:
        print(f"{name}: AUTH FAILED — check pubkey-chain config on this device\n")
    except Exception as e:
        print(f"{name}: ERROR — {e}\n")
    finally:
        client.close()


def main():
    private_key = paramiko.RSAKey.from_private_key_file(PRIVATE_KEY_PATH)
    for name, ip in DEVICES.items():
        check_device(name, ip, private_key)


if __name__ == "__main__":
    main()