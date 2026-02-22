"""Tests for config generator."""
import pytest
from netsynth.generator import ConfigGenerator


class TestGenerate:
    def test_cisco_ios(self, generator):
        result = generator.generate(platform="cisco_ios")
        assert result.is_valid
        assert "hostname" in result.config
        assert "interface" in result.config.lower()

    def test_junos(self, generator):
        result = generator.generate(platform="junos")
        assert "set system host-name" in result.config

    def test_arista_eos(self, generator):
        result = generator.generate(platform="arista_eos")
        assert "hostname" in result.config

    def test_ospf_routing(self, generator):
        result = generator.generate(platform="cisco_ios", routing="ospf")
        assert "router ospf" in result.config

    def test_bgp_routing(self, generator):
        result = generator.generate(platform="cisco_ios", routing="bgp")
        assert "router bgp" in result.config

    def test_custom_hostname(self, generator):
        result = generator.generate(hostname="test-router")
        assert "test-router" in result.config

    def test_unknown_platform(self, generator):
        with pytest.raises(ValueError):
            generator.generate(platform="unknown")


class TestGenerateInvalid:
    def test_invalid_has_mutations(self, generator):
        result = generator.generate_invalid()
        assert not result.is_valid
        assert len(result.mutations) > 0

    def test_specific_mutation(self, generator):
        result = generator.generate_invalid(mutation_name="plaintext_password")
        assert "plaintext_password" in result.mutations

    def test_multiple_mutations(self, generator):
        result = generator.generate_invalid(mutation_count=3)
        assert len(result.mutations) == 3


class TestBatch:
    def test_batch_count(self, generator):
        configs = generator.generate_batch(count=20, seed=42)
        assert len(configs) == 20

    def test_batch_ratio(self, generator):
        configs = generator.generate_batch(count=100, invalid_ratio=0.3, seed=42)
        invalid = sum(1 for c in configs if not c.is_valid)
        assert 25 <= invalid <= 35  # Allow some variance

    def test_batch_reproducible(self):
        g1 = ConfigGenerator(seed=42)
        g2 = ConfigGenerator(seed=42)
        c1 = g1.generate_batch(count=10, seed=42)
        c2 = g2.generate_batch(count=10, seed=42)
        assert [c.is_valid for c in c1] == [c.is_valid for c in c2]
