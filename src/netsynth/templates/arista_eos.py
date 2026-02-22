"""Arista EOS config templates."""
from __future__ import annotations
import random
from netsynth.parameters import (
    random_hostname, random_ip, random_subnet, random_asn,
    random_interfaces, NTP_SERVERS, DNS_SERVERS, SYSLOG_SERVERS,
)


def _mask_to_prefix_len(mask: str) -> int:
    """Convert dotted-decimal mask to prefix length."""
    return sum(bin(int(octet)).count("1") for octet in mask.split("."))


def generate_base(hostname: str | None = None) -> list[str]:
    hostname = hostname or random_hostname()
    return [
        f"hostname {hostname}",
        "!",
        "management api http-commands",
        "   no shutdown",
        "!",
        "management ssh",
        "   idle-timeout 15",
        "   no shutdown",
        "!",
    ]


def generate_interfaces(count: int = 4) -> list[str]:
    lines = []
    interfaces = random_interfaces("arista_eos", count)
    for iface in interfaces:
        ip, mask = random_subnet()
        prefix_len = _mask_to_prefix_len(mask)
        lines.extend([
            f"interface {iface}",
            f"   description Link to {random_hostname()}",
            f"   ip address {ip}/{prefix_len}",
            "   no shutdown",
            "!",
        ])
    lo_ip = random_ip()
    lines.extend(["interface Loopback0", f"   ip address {lo_ip}/32", "!"])
    return lines


def generate_bgp(local_asn: int | None = None, neighbor_count: int = 2) -> list[str]:
    local_asn = local_asn or random_asn()
    lines = [f"router bgp {local_asn}", f"   router-id {random_ip()}"]
    for _ in range(neighbor_count):
        neighbor_ip = random_ip()
        remote_asn = random_asn()
        lines.extend([
            f"   neighbor {neighbor_ip} remote-as {remote_asn}",
            f"   neighbor {neighbor_ip} description Peer-{random_hostname()}",
        ])
    lines.extend(["   redistribute connected", "!"])
    return lines


def generate_services() -> list[str]:
    lines = []
    for srv in random.sample(NTP_SERVERS, min(2, len(NTP_SERVERS))):
        lines.append(f"ntp server {srv}")
    for srv in random.sample(DNS_SERVERS, min(2, len(DNS_SERVERS))):
        lines.append(f"ip name-server {srv}")
    srv = random.choice(SYSLOG_SERVERS)
    lines.extend([f"logging host {srv}", "logging level all informational", "!"])
    return lines


def generate_full_config(hostname: str | None = None, interfaces: int = 4,
                          routing: str = "bgp") -> str:
    lines = generate_base(hostname)
    lines.extend(generate_interfaces(interfaces))
    if routing in ("bgp", "both"):
        lines.extend(generate_bgp())
    lines.extend(generate_services())
    lines.append("end")
    return "\n".join(lines)
