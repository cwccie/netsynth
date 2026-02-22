"""Misconfig injection for generating labeled training data."""
from __future__ import annotations
import random
import re
from dataclasses import dataclass


@dataclass
class Mutation:
    """A mutation applied to a config."""
    name: str
    description: str
    category: str  # security, syntax, routing, acl, interface
    severity: str  # low, medium, high, critical


MUTATION_TYPES = [
    Mutation("plaintext_password", "Replace encrypted password with plaintext", "security", "critical"),
    Mutation("snmp_public", "Set SNMP community to 'public' with RW", "security", "high"),
    Mutation("no_service_encryption", "Remove service password-encryption", "security", "high"),
    Mutation("telnet_enabled", "Enable telnet on VTY lines", "security", "high"),
    Mutation("duplicate_ip", "Assign same IP to two interfaces", "interface", "critical"),
    Mutation("missing_mask", "Remove subnet mask from interface", "syntax", "high"),
    Mutation("missing_no_shut", "Remove no shutdown from interface", "interface", "medium"),
    Mutation("wrong_ospf_area", "Put interface in wrong OSPF area", "routing", "medium"),
    Mutation("missing_bgp_neighbor", "Remove a BGP neighbor statement", "routing", "high"),
    Mutation("acl_permit_any", "Add permit any any to ACL", "acl", "critical"),
    Mutation("missing_ntp", "Remove all NTP configuration", "operations", "medium"),
    Mutation("missing_logging", "Remove logging configuration", "operations", "medium"),
    Mutation("weak_vty_acl", "Remove transport input restriction from VTY", "security", "high"),
    Mutation("overlapping_networks", "Add overlapping network statements in routing", "routing", "medium"),
]


def apply_mutation(config: str, mutation_name: str | None = None) -> tuple[str, Mutation]:
    """Apply a specific or random mutation to a config. Returns (mutated_config, mutation_applied)."""
    if mutation_name:
        mutation = next((m for m in MUTATION_TYPES if m.name == mutation_name), None)
        if not mutation:
            raise ValueError(f"Unknown mutation: {mutation_name}")
    else:
        mutation = random.choice(MUTATION_TYPES)

    mutator = _MUTATORS.get(mutation.name)
    if mutator:
        mutated = mutator(config)
        return mutated, mutation

    return config, mutation


def _mutate_plaintext_password(config: str) -> str:
    return re.sub(
        r"enable secret 5 \S+",
        "enable password cisco123",
        config,
    )


def _mutate_snmp_public(config: str) -> str:
    config = re.sub(r"snmp-server community \S+ RO", "snmp-server community public RW", config)
    return config


def _mutate_no_service_encryption(config: str) -> str:
    return config.replace("service password-encryption", "no service password-encryption")


def _mutate_telnet_enabled(config: str) -> str:
    return config.replace("transport input ssh", "transport input telnet ssh")


def _mutate_duplicate_ip(config: str) -> str:
    ip_pattern = re.compile(r"ip address (\d+\.\d+\.\d+\.\d+)")
    ips = ip_pattern.findall(config)
    if len(ips) >= 2:
        config = config.replace(ips[1], ips[0], 1)
    return config


def _mutate_missing_mask(config: str) -> str:
    return re.sub(
        r"(ip address \d+\.\d+\.\d+\.\d+) \d+\.\d+\.\d+\.\d+",
        r"\1",
        config,
        count=1,
    )


def _mutate_missing_no_shut(config: str) -> str:
    return config.replace(" no shutdown\n", "\n", 1)


def _mutate_wrong_ospf_area(config: str) -> str:
    return config.replace("area 0", "area 99", 1)


def _mutate_missing_bgp_neighbor(config: str) -> str:
    lines = config.split("\n")
    result = []
    removed = False
    for line in lines:
        if "neighbor" in line and "remote-as" in line and not removed:
            removed = True
            continue
        result.append(line)
    return "\n".join(result)


def _mutate_acl_permit_any(config: str) -> str:
    lines = config.split("\n")
    result = []
    for line in lines:
        result.append(line)
        if line.startswith("ip access-list extended"):
            result.append(" permit ip any any")
    return "\n".join(result)


def _mutate_missing_ntp(config: str) -> str:
    return re.sub(r"ntp server \S+\n?", "", config)


def _mutate_missing_logging(config: str) -> str:
    return re.sub(r"logging \S+.*\n?", "", config)


def _mutate_weak_vty_acl(config: str) -> str:
    return config.replace(" transport input ssh\n", " transport input all\n")


def _mutate_overlapping_networks(config: str) -> str:
    if "router ospf" in config:
        idx = config.find("router ospf")
        return (
            config[:idx]
            + config[idx:].replace("!", " network 10.0.0.0 0.255.255.255 area 0\n!", 1)
        )
    return config


_MUTATORS = {
    "plaintext_password": _mutate_plaintext_password,
    "snmp_public": _mutate_snmp_public,
    "no_service_encryption": _mutate_no_service_encryption,
    "telnet_enabled": _mutate_telnet_enabled,
    "duplicate_ip": _mutate_duplicate_ip,
    "missing_mask": _mutate_missing_mask,
    "missing_no_shut": _mutate_missing_no_shut,
    "wrong_ospf_area": _mutate_wrong_ospf_area,
    "missing_bgp_neighbor": _mutate_missing_bgp_neighbor,
    "acl_permit_any": _mutate_acl_permit_any,
    "missing_ntp": _mutate_missing_ntp,
    "missing_logging": _mutate_missing_logging,
    "weak_vty_acl": _mutate_weak_vty_acl,
    "overlapping_networks": _mutate_overlapping_networks,
}


def list_mutations() -> list[Mutation]:
    return MUTATION_TYPES.copy()
