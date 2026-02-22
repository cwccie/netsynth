"""Tests for topology generation."""


class TestSpineLeaf:
    def test_basic(self, topo_generator):
        topo = topo_generator.generate_spine_leaf(spines=2, leaves=4)
        assert len(topo.devices) == 6
        assert len(topo.links) == 8  # 4 leaves * 2 spines

    def test_device_roles(self, topo_generator):
        topo = topo_generator.generate_spine_leaf(spines=2, leaves=3)
        spines = [d for d in topo.devices if d.role == "spine"]
        leaves = [d for d in topo.devices if d.role == "leaf"]
        assert len(spines) == 2
        assert len(leaves) == 3

    def test_loopback_ips(self, topo_generator):
        topo = topo_generator.generate_spine_leaf()
        for device in topo.devices:
            assert device.loopback_ip != ""

    def test_link_ips_unique(self, topo_generator):
        topo = topo_generator.generate_spine_leaf()
        all_ips = [lnk.ip_a for lnk in topo.links] + [lnk.ip_b for lnk in topo.links]
        assert len(all_ips) == len(set(all_ips))


class TestThreeTier:
    def test_basic(self, topo_generator):
        topo = topo_generator.generate_three_tier(core=2, distribution=4, access=8)
        assert len(topo.devices) == 14
        assert len(topo.links) > 0

    def test_device_roles(self, topo_generator):
        topo = topo_generator.generate_three_tier(core=2, distribution=2, access=4)
        roles = {d.role for d in topo.devices}
        assert "core" in roles
        assert "distribution" in roles
        assert "access" in roles

    def test_get_device(self, topo_generator):
        topo = topo_generator.generate_spine_leaf()
        assert topo.get_device("spine-01") is not None
        assert topo.get_device("nonexistent") is None
