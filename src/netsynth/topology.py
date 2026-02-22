"""Multi-device topology generator with consistent addressing."""
from __future__ import annotations
import random
from dataclasses import dataclass, field
from netsynth.templates import VENDOR_GENERATORS


@dataclass
class DeviceNode:
    """A device in the topology."""
    hostname: str
    role: str  # core, distribution, access, edge
    platform: str  # cisco_ios, junos, arista_eos
    loopback_ip: str = ""
    interfaces: dict[str, str] = field(default_factory=dict)  # iface_name -> ip
    config: str = ""


@dataclass
class Link:
    """A link between two devices."""
    device_a: str
    interface_a: str
    ip_a: str
    device_b: str
    interface_b: str
    ip_b: str
    subnet: str = ""


@dataclass
class Topology:
    """Generated topology."""
    devices: list[DeviceNode] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def get_device(self, hostname: str) -> DeviceNode | None:
        for d in self.devices:
            if d.hostname == hostname:
                return d
        return None


class TopologyGenerator:
    """Generates consistent multi-device topologies."""

    def __init__(self, seed: int | None = None):
        if seed is not None:
            random.seed(seed)
        self._link_subnet_counter = 0

    def generate_spine_leaf(self, spines: int = 2, leaves: int = 4,
                             platform: str = "cisco_ios") -> Topology:
        """Generate a spine-leaf topology."""
        topo = Topology(metadata={"type": "spine-leaf", "spines": spines, "leaves": leaves})

        spine_devices = []
        for i in range(spines):
            hostname = f"spine-{i+1:02d}"
            device = DeviceNode(
                hostname=hostname, role="spine", platform=platform,
                loopback_ip=f"10.255.0.{i+1}",
            )
            spine_devices.append(device)
            topo.devices.append(device)

        leaf_devices = []
        for i in range(leaves):
            hostname = f"leaf-{i+1:02d}"
            device = DeviceNode(
                hostname=hostname, role="leaf", platform=platform,
                loopback_ip=f"10.255.1.{i+1}",
            )
            leaf_devices.append(device)
            topo.devices.append(device)

        # Connect every leaf to every spine
        for leaf in leaf_devices:
            for j, spine in enumerate(spine_devices):
                self._link_subnet_counter += 1
                subnet_base = f"10.{self._link_subnet_counter}.0"
                link = Link(
                    device_a=spine.hostname,
                    interface_a=f"Ethernet{len(spine.interfaces)+1}",
                    ip_a=f"{subnet_base}.1",
                    device_b=leaf.hostname,
                    interface_b=f"Ethernet{len(leaf.interfaces)+1}",
                    ip_b=f"{subnet_base}.2",
                    subnet=f"{subnet_base}.0/30",
                )
                spine.interfaces[link.interface_a] = link.ip_a
                leaf.interfaces[link.interface_b] = link.ip_b
                topo.links.append(link)

        # Generate configs
        for device in topo.devices:
            gen = VENDOR_GENERATORS.get(platform)
            if gen:
                device.config = gen(
                    hostname=device.hostname,
                    interfaces=len(device.interfaces),
                    routing="bgp" if device.role == "spine" else "ospf",
                )

        return topo

    def generate_three_tier(self, core: int = 2, distribution: int = 4,
                             access: int = 8, platform: str = "cisco_ios") -> Topology:
        """Generate a three-tier campus topology."""
        topo = Topology(metadata={"type": "three-tier"})

        all_devices = []
        for i in range(core):
            d = DeviceNode(
                hostname=f"core-{i+1:02d}", role="core", platform=platform,
                loopback_ip=f"10.255.0.{i+1}",
            )
            topo.devices.append(d)
            all_devices.append(("core", d))

        for i in range(distribution):
            d = DeviceNode(
                hostname=f"dist-{i+1:02d}", role="distribution", platform=platform,
                loopback_ip=f"10.255.1.{i+1}",
            )
            topo.devices.append(d)
            all_devices.append(("dist", d))

        for i in range(access):
            d = DeviceNode(
                hostname=f"access-{i+1:02d}", role="access", platform=platform,
                loopback_ip=f"10.255.2.{i+1}",
            )
            topo.devices.append(d)
            all_devices.append(("access", d))

        # Core full mesh
        cores = [d for r, d in all_devices if r == "core"]
        for i, c1 in enumerate(cores):
            for c2 in cores[i+1:]:
                self._add_link(topo, c1, c2)

        # Distribution to all cores
        dists = [d for r, d in all_devices if r == "dist"]
        for dist in dists:
            for core_dev in cores:
                self._add_link(topo, dist, core_dev)

        # Access to 2 distribution
        accesses = [d for r, d in all_devices if r == "access"]
        for acc in accesses:
            for dist in random.sample(dists, min(2, len(dists))):
                self._add_link(topo, acc, dist)

        return topo

    def _add_link(self, topo: Topology, dev_a: DeviceNode, dev_b: DeviceNode) -> None:
        self._link_subnet_counter += 1
        subnet_base = f"10.{self._link_subnet_counter // 256}.{self._link_subnet_counter % 256}"
        link = Link(
            device_a=dev_a.hostname,
            interface_a=f"GigabitEthernet0/{len(dev_a.interfaces)}",
            ip_a=f"{subnet_base}.1",
            device_b=dev_b.hostname,
            interface_b=f"GigabitEthernet0/{len(dev_b.interfaces)}",
            ip_b=f"{subnet_base}.2",
            subnet=f"{subnet_base}.0/30",
        )
        dev_a.interfaces[link.interface_a] = link.ip_a
        dev_b.interfaces[link.interface_b] = link.ip_b
        topo.links.append(link)
