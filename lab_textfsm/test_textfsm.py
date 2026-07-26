import pytest
from netmiko import ConnectHandler
from textfsmlab import configure_descriptions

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

EXPECTED = {
    "R1-P": {
        "GigabitEthernet0/1": "Connect to PC",
        "GigabitEthernet0/2": "Connect to G0/1 of R2-P",
    },
    "R2-P": {
        "GigabitEthernet0/1": "Connect to G0/2 of R1-P",
        "GigabitEthernet0/2": "Connect to G0/1 of S1-P",
        "GigabitEthernet0/3": "Connect to WAN",
    },
    "S1-P": {
        "GigabitEthernet0/1": "Connect to G0/2 of R2-P",
        "GigabitEthernet1/1": "Connect to PC",
    },
}

@pytest.fixture(scope="module")
def applied_descriptions():
    """Runs textfsmlab.py's configuration once for all tests in this module."""
    results = {}
    for name, device in DEVICES.items():
        results[name] = configure_descriptions(device, name)
    return results

@pytest.mark.parametrize("device_name", DEVICES.keys())
def test_descriptions_match_topology(applied_descriptions, device_name):
    actual = applied_descriptions[device_name]
    expected = EXPECTED[device_name]
    for interface, expected_desc in expected.items():
        assert interface in actual, f"{device_name}: {interface} missing from applied config"
        assert actual[interface] == expected_desc, (
            f"{device_name} {interface}: expected '{expected_desc}', "
            f"got '{actual[interface]}'"
        )