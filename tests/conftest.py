"""Test fixtures for netsynth."""
import pytest
from netsynth.generator import ConfigGenerator
from netsynth.topology import TopologyGenerator


@pytest.fixture
def generator():
    return ConfigGenerator(seed=42)

@pytest.fixture
def topo_generator():
    return TopologyGenerator(seed=42)
