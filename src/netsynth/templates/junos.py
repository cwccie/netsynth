"""JunOS config templates."""
from __future__ import annotations
import random
from netsynth.parameters import (
    random_hostname, random_ip, random_asn, random_interfaces,
    NTP_SERVERS, DNS_SERVERS, SYSLOG_SERVERS,
)


def generate_base(hostname: str | None = None) -> list[str]:
    hostname = hostname or random_hostname()
    return [
        f"set system host-name {hostname}",
        "set system services ssh protocol-version v2",
        "set system services netconf ssh",
        f"set system domain-name {hostname.split('-')[0]}.corp.local",
        "set system syslog user * any emergency",
        "set system syslog file messages any notice",
    ]


def generate_interfaces(count: int = 4) -> list[str]:
    lines = []
    interfaces = random_interfaces("junos", count)
    for iface in interfaces:
        ip = random_ip()
        prefix = random.choice([24, 25, 26, 30])
        lines.extend([
            f"set interfaces {iface} unit 0 family inet address {ip}/{prefix}",
            f"set interfaces {iface} description \"Link to {random_hostname()}\"",
        ])
    lo_ip = random_ip()
    lines.append(f"set interfaces lo0 unit 0 family inet address {lo_ip}/32")
    return lines


def generate_ospf(area: str = "0.0.0.0", interface_count: int = 3) -> list[str]:
    lines = [f"set routing-options router-id {random_ip()}"]
    interfaces = random_interfaces("junos", interface_count)
    for iface in interfaces:
        lines.append(f"set protocols ospf area {area} interface {iface}")
    lines.append(f"set protocols ospf area {area} interface lo0.0 passive")
    return lines


def generate_bgp(local_asn: int | None = None, neighbor_count: int = 2) -> list[str]:
    local_asn = local_asn or random_asn()
    lines = [
        f"set routing-options autonomous-system {local_asn}",
        f"set routing-options router-id {random_ip()}",
    ]
    for i in range(neighbor_count):
        neighbor_ip = random_ip()
        remote_asn = random_asn()
        group = f"EBGP-PEER-{i+1}"
        lines.extend([
            f"set protocols bgp group {group} type external",
            f"set protocols bgp group {group} peer-as {remote_asn}",
            f"set protocols bgp group {group} neighbor {neighbor_ip}",
            f"set protocols bgp group {group} neighbor {neighbor_ip} description Peer-{random_hostname()}",
        ])
    return lines


def generate_firewall() -> list[str]:
    lines = []
    filter_name = random.choice(["PROTECT-RE", "MGMT-FILTER", "EDGE-FILTER"])
    lines.extend([
        f"set firewall filter {filter_name} term ALLOW-SSH from protocol tcp",
        f"set firewall filter {filter_name} term ALLOW-SSH from destination-port 22",
        f"set firewall filter {filter_name} term ALLOW-SSH then accept",
        f"set firewall filter {filter_name} term ALLOW-ICMP from protocol icmp",
        f"set firewall filter {filter_name} term ALLOW-ICMP then accept",
        f"set firewall filter {filter_name} term DENY-ALL then discard",
    ])
    return lines


def generate_services() -> list[str]:
    lines = []
    for srv in random.sample(NTP_SERVERS, min(2, len(NTP_SERVERS))):
        lines.append(f"set system ntp server {srv}")
    for srv in random.sample(DNS_SERVERS, min(2, len(DNS_SERVERS))):
        lines.append(f"set system name-server {srv}")
    srv = random.choice(SYSLOG_SERVERS)
    lines.append(f"set system syslog host {srv} any info")
    return lines


def generate_full_config(hostname: str | None = None, interfaces: int = 4,
                          routing: str = "ospf") -> str:
    lines = generate_base(hostname)
    lines.extend(generate_interfaces(interfaces))
    if routing == "ospf":
        lines.extend(generate_ospf())
    elif routing == "bgp":
        lines.extend(generate_bgp())
    elif routing == "both":
        lines.extend(generate_ospf())
        lines.extend(generate_bgp())
    lines.extend(generate_firewall())
    lines.extend(generate_services())
    return "\n".join(lines)
