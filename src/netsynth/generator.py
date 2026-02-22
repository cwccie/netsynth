"""Main config generator."""
from __future__ import annotations
import random
import logging
from dataclasses import dataclass, field
from typing import Any

from netsynth.templates import VENDOR_GENERATORS
from netsynth.mutations import apply_mutation

logger = logging.getLogger(__name__)


@dataclass
class GeneratedConfig:
    """A generated config with metadata."""
    config: str
    hostname: str = ""
    platform: str = "cisco_ios"
    routing: str = "ospf"
    is_valid: bool = True
    mutations: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class ConfigGenerator:
    """Generates synthetic network configs."""

    def __init__(self, seed: int | None = None):
        if seed is not None:
            random.seed(seed)

    def generate(self, platform: str = "cisco_ios", routing: str = "ospf",
                 hostname: str | None = None, interfaces: int = 4) -> GeneratedConfig:
        """Generate a single valid config."""
        gen = VENDOR_GENERATORS.get(platform)
        if gen is None:
            raise ValueError(
                f"Unknown platform: {platform}. Available: {list(VENDOR_GENERATORS.keys())}"
            )

        config = gen(hostname=hostname, interfaces=interfaces, routing=routing)
        return GeneratedConfig(
            config=config,
            hostname=hostname or "generated",
            platform=platform,
            routing=routing,
            is_valid=True,
        )

    def generate_invalid(self, platform: str = "cisco_ios", routing: str = "ospf",
                          mutation_name: str | None = None,
                          mutation_count: int = 1) -> GeneratedConfig:
        """Generate a config with intentional misconfigs."""
        result = self.generate(platform=platform, routing=routing)
        config = result.config
        mutations_applied = []

        for _ in range(mutation_count):
            config, mutation = apply_mutation(config, mutation_name)
            mutations_applied.append(mutation.name)

        result.config = config
        result.is_valid = False
        result.mutations = mutations_applied
        return result

    def generate_batch(self, count: int = 100, platform: str = "cisco_ios",
                       invalid_ratio: float = 0.3,
                       seed: int | None = None) -> list[GeneratedConfig]:
        """Generate a batch of configs for training data."""
        if seed is not None:
            random.seed(seed)

        configs = []
        invalid_count = int(count * invalid_ratio)
        valid_count = count - invalid_count

        routing_options = ["ospf", "bgp", "both"]
        for i in range(valid_count):
            routing = random.choice(routing_options)
            configs.append(self.generate(platform=platform, routing=routing))

        for i in range(invalid_count):
            routing = random.choice(routing_options)
            mutation_count = random.choice([1, 1, 1, 2])
            configs.append(
                self.generate_invalid(
                    platform=platform, routing=routing, mutation_count=mutation_count,
                )
            )

        random.shuffle(configs)
        return configs
