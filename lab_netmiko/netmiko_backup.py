import os
from netmiko import ConnectHandler

KEY_FILE = r"C:\Users\sarin\.ssh\id_rsa"

BASE = {
    "device_type": "cisco_ios",
    "username": "admin",
    "use_keys": True,
    "key_file": KEY_FILE,
}

S1 = {**BASE, "host": "172.31.140.3"}
R1 = {**BASE, "host": "172.31.140.4"}
R2 = {**BASE, "host": "172.31.140.5"}

OUTPUT_DIR = "configs"


def sh_run_and_save(device, label):
    conn = ConnectHandler(**device)
    conn.enable()

    output = conn.send_command("show running-config")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, f"{label}.sh")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(output + "\n")
    print(f"{label}: sh run saved -> {filepath}")

    conn.save_config()
    print(f"{label}: write memory done")

    conn.disconnect()
    print(f"{label}: done\n")


if __name__ == "__main__":
    sh_run_and_save(S1, "s1")
    sh_run_and_save(R1, "r1")
    sh_run_and_save(R2, "r2")