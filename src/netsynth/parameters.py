"""Realistic parameter pools for config generation."""
from __future__ import annotations
import random

CISCO_INTERFACES = [
    "GigabitEthernet0/{}", "GigabitEthernet1/{}", "TenGigabitEthernet0/{}",
    "FastEthernet0/{}", "Loopback{}", "Vlan{}",
]
JUNOS_INTERFACES = [
    "ge-0/0/{}", "xe-0/0/{}", "et-0/0/{}", "lo0.{}", "irb.{}",
]
ARISTA_INTERFACES = [
    "Ethernet{}", "Loopback{}", "Vlan{}", "Management1",
]

HOSTNAMES_PREFIX = [
    "core", "dist", "access", "edge", "border", "spine", "leaf",
    "fw", "rtr", "sw", "gw", "dc",
]
HOSTNAMES_SUFFIX = ["01", "02", "03", "04", "05", "a", "b"]
LOCATIONS = ["nyc", "lax", "chi", "dfw", "sea", "iad", "sjc", "atl"]

RFC1918_RANGES = ["10.{}.{}.{}", "172.{}.{}.{}", "192.168.{}.{}"]
COMMON_ASNS = list(range(64512, 64530)) + list(range(65000, 65010))
VLAN_IDS = list(range(2, 200)) + list(range(300, 400)) + list(range(1000, 1050))
NTP_SERVERS = ["0.pool.ntp.org", "1.pool.ntp.org", "time.google.com", "time.cloudflare.com"]
DNS_SERVERS = ["8.8.8.8", "8.8.4.4", "1.1.1.1", "1.0.0.1", "208.67.222.222"]
SYSLOG_SERVERS = ["10.255.0.10", "10.255.0.11", "syslog.corp.local"]
SNMP_COMMUNITIES = ["public", "private", "monitoring", "netops"]
BANDWIDTH_VALUES = [100, 250, 500, 1000, 2000, 5000, 10000]
PROTOCOLS = ["ospf", "bgp", "eigrp", "static", "rip"]


def random_hostname() -> str:
    prefix = random.choice(HOSTNAMES_PREFIX)
    suffix = random.choice(HOSTNAMES_SUFFIX)
    location = random.choice(LOCATIONS)
    return f"{prefix}-{location}-{suffix}"


def random_ip(prefix: str = "10") -> str:
    if prefix == "10":
        return f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"
    elif prefix == "172":
        return f"172.{random.randint(16,31)}.{random.randint(0,255)}.{random.randint(1,254)}"
    elif prefix == "192":
        return f"192.168.{random.randint(0,255)}.{random.randint(1,254)}"
    return f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"


def random_subnet() -> tuple[str, str]:
    prefix_len = random.choice([24, 25, 26, 27, 28, 30])
    masks = {24: "255.255.255.0", 25: "255.255.255.128", 26: "255.255.255.192",
             27: "255.255.255.224", 28: "255.255.255.240", 30: "255.255.255.252"}
    ip = random_ip()
    return ip, masks[prefix_len]


def random_asn() -> int:
    return random.choice(COMMON_ASNS)


def random_vlan() -> int:
    return random.choice(VLAN_IDS)


def random_interfaces(platform: str, count: int = 4) -> list[str]:
    if platform == "cisco_ios":
        templates = CISCO_INTERFACES[:3]
    elif platform == "junos":
        templates = JUNOS_INTERFACES[:3]
    elif platform == "arista_eos":
        templates = ARISTA_INTERFACES[:2]
    else:
        templates = CISCO_INTERFACES[:3]

    interfaces = []
    for i in range(count):
        tpl = random.choice(templates)
        interfaces.append(tpl.format(i))
    return interfaces
