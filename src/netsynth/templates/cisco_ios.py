"""Cisco IOS config templates."""
from __future__ import annotations
import random
from netsynth.parameters import (
    random_hostname, random_ip, random_subnet, random_asn,
    random_interfaces, NTP_SERVERS, DNS_SERVERS,
    SYSLOG_SERVERS, SNMP_COMMUNITIES,
)


def generate_base(hostname: str | None = None) -> list[str]:
    hostname = hostname or random_hostname()
    lines = [
        f"hostname {hostname}",
        "!",
        "service timestamps debug datetime msec",
        "service timestamps log datetime msec",
        "service password-encryption",
        "!",
        f"enable secret 5 $1$xyz${random.randbytes(8).hex()[:16]}",
        "!",
    ]
    return lines


def generate_interfaces(count: int = 4, hostname: str | None = None) -> list[str]:
    lines = []
    interfaces = random_interfaces("cisco_ios", count)
    for iface in interfaces:
        ip, mask = random_subnet()
        lines.extend([
            f"interface {iface}",
            f" description Link to {random_hostname()}",
            f" ip address {ip} {mask}",
            " no shutdown",
            "!",
        ])
    # Add a loopback
    lo_ip = random_ip()
    lines.extend([
        "interface Loopback0",
        f" ip address {lo_ip} 255.255.255.255",
        "!",
    ])
    return lines


def generate_ospf(area: int = 0, networks: int = 3) -> list[str]:
    process_id = random.randint(1, 100)
    lines = [f"router ospf {process_id}", f" router-id {random_ip()}"]
    for _ in range(networks):
        ip, mask = random_subnet()
        wildcard = ".".join(str(255 - int(o)) for o in mask.split("."))
        lines.append(f" network {ip} {wildcard} area {area}")
    lines.append("!")
    return lines


def generate_bgp(local_asn: int | None = None, neighbor_count: int = 2) -> list[str]:
    local_asn = local_asn or random_asn()
    lines = [f"router bgp {local_asn}", f" bgp router-id {random_ip()}"]
    for _ in range(neighbor_count):
        neighbor_ip = random_ip()
        remote_asn = random_asn()
        lines.extend([
            f" neighbor {neighbor_ip} remote-as {remote_asn}",
            f" neighbor {neighbor_ip} description Peer-{random_hostname()}",
        ])
    lines.extend([
        " address-family ipv4 unicast",
        "  redistribute connected",
        " exit-address-family",
        "!",
    ])
    return lines


def generate_acl(count: int = 2) -> list[str]:
    lines = []
    for i in range(count):
        acl_name = f"ACL-{random.choice(['MGMT', 'GUEST', 'INFRA', 'INTERNET', 'VPN'])}-{i+1}"
        lines.append(f"ip access-list extended {acl_name}")
        for _ in range(random.randint(2, 6)):
            action = random.choice(["permit", "deny"])
            proto = random.choice(["ip", "tcp", "udp", "icmp"])
            src = random.choice([random_ip(), "any", f"{random_ip()} 0.0.0.255"])
            dst = random.choice([random_ip(), "any", f"{random_ip()} 0.0.0.255"])
            if proto in ("tcp", "udp"):
                port = random.choice(["eq 22", "eq 80", "eq 443", "eq 53", "range 1024 65535", ""])
                lines.append(f" {action} {proto} {src} {dst} {port}".rstrip())
            else:
                lines.append(f" {action} {proto} {src} {dst}")
        lines.append("!")
    return lines


def generate_services() -> list[str]:
    lines = []
    # NTP
    for srv in random.sample(NTP_SERVERS, min(2, len(NTP_SERVERS))):
        lines.append(f"ntp server {srv}")
    # DNS
    for srv in random.sample(DNS_SERVERS, min(2, len(DNS_SERVERS))):
        lines.append(f"ip name-server {srv}")
    # Syslog
    srv = random.choice(SYSLOG_SERVERS)
    lines.extend([f"logging host {srv}", "logging trap informational", "logging buffered 65536"])
    # SNMP
    comm = random.choice(SNMP_COMMUNITIES)
    lines.append(f"snmp-server community {comm} RO")
    lines.append("!")
    return lines


def generate_vty() -> list[str]:
    return [
        "line con 0", " logging synchronous", "!",
        "line vty 0 4", " transport input ssh", " login local", "!",
        "line vty 5 15", " transport input ssh", " login local", "!",
    ]


def generate_full_config(hostname: str | None = None, interfaces: int = 4,
                          routing: str = "ospf") -> str:
    lines = generate_base(hostname)
    lines.extend(generate_interfaces(interfaces, hostname))
    if routing == "ospf":
        lines.extend(generate_ospf())
    elif routing == "bgp":
        lines.extend(generate_bgp())
    elif routing == "both":
        lines.extend(generate_ospf())
        lines.extend(generate_bgp())
    lines.extend(generate_acl())
    lines.extend(generate_services())
    lines.extend(generate_vty())
    lines.append("end")
    return "\n".join(lines)
