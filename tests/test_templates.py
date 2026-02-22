"""Tests for vendor templates."""
from netsynth.templates.cisco_ios import generate_full_config as cisco_gen
from netsynth.templates.junos import generate_full_config as junos_gen
from netsynth.templates.arista_eos import generate_full_config as arista_gen
from netsynth.templates import VENDOR_GENERATORS
import random


class TestCiscoIOS:
    def test_has_hostname(self):
        random.seed(42)
        config = cisco_gen(hostname="test-rtr")
        assert "hostname test-rtr" in config

    def test_has_interfaces(self):
        random.seed(42)
        config = cisco_gen()
        assert "interface" in config

    def test_has_ospf(self):
        random.seed(42)
        config = cisco_gen(routing="ospf")
        assert "router ospf" in config

    def test_has_bgp(self):
        random.seed(42)
        config = cisco_gen(routing="bgp")
        assert "router bgp" in config

    def test_has_acl(self):
        random.seed(42)
        config = cisco_gen()
        assert "access-list" in config

    def test_has_services(self):
        random.seed(42)
        config = cisco_gen()
        assert "ntp server" in config
        assert "logging" in config


class TestJunOS:
    def test_has_hostname(self):
        random.seed(42)
        config = junos_gen(hostname="test-junos")
        assert "set system host-name test-junos" in config

    def test_has_interfaces(self):
        random.seed(42)
        config = junos_gen()
        assert "set interfaces" in config

    def test_has_ospf(self):
        random.seed(42)
        config = junos_gen(routing="ospf")
        assert "protocols ospf" in config

    def test_has_firewall(self):
        random.seed(42)
        config = junos_gen()
        assert "firewall filter" in config


class TestAristaEOS:
    def test_has_hostname(self):
        random.seed(42)
        config = arista_gen(hostname="test-arista")
        assert "hostname test-arista" in config

    def test_has_interfaces(self):
        random.seed(42)
        config = arista_gen()
        assert "interface" in config.lower()

    def test_has_management(self):
        random.seed(42)
        config = arista_gen()
        assert "management" in config


class TestVendorRegistry:
    def test_all_vendors(self):
        assert "cisco_ios" in VENDOR_GENERATORS
        assert "junos" in VENDOR_GENERATORS
        assert "arista_eos" in VENDOR_GENERATORS

    def test_all_generate(self):
        random.seed(42)
        for vendor, gen in VENDOR_GENERATORS.items():
            config = gen()
            assert len(config) > 100, f"{vendor} generated too short config"
