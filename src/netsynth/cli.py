"""CLI interface for netsynth."""
from __future__ import annotations
import logging
import click

from netsynth.generator import ConfigGenerator
from netsynth.dataset import build_dataset, export_json, export_jsonl, export_csv
from netsynth.mutations import list_mutations
from netsynth.topology import TopologyGenerator


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose logging")
def cli(verbose: bool) -> None:
    """netsynth -- Synthetic network config generator."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(level=level, format="%(name)s %(levelname)s: %(message)s")


@cli.command()
@click.option(
    "--platform", "-p", default="cisco_ios",
    type=click.Choice(["cisco_ios", "junos", "arista_eos"]),
)
@click.option(
    "--routing", "-r", default="ospf",
    type=click.Choice(["ospf", "bgp", "both"]),
)
@click.option("--hostname", "-H", default=None, help="Device hostname")
@click.option("--interfaces", "-i", default=4, help="Number of interfaces")
@click.option("--invalid", is_flag=True, help="Generate with misconfigs")
@click.option("--mutation", "-m", default=None, help="Specific mutation to apply")
@click.option("--seed", "-s", default=None, type=int, help="Random seed")
def generate(platform: str, routing: str, hostname: str | None, interfaces: int,
             invalid: bool, mutation: str | None, seed: int | None) -> None:
    """Generate a single config."""
    gen = ConfigGenerator(seed=seed)
    if invalid:
        result = gen.generate_invalid(platform=platform, routing=routing, mutation_name=mutation)
        click.echo(f"# Mutations: {', '.join(result.mutations)}", err=True)
    else:
        result = gen.generate(
            platform=platform, routing=routing, hostname=hostname, interfaces=interfaces,
        )
    click.echo(result.config)


@cli.command()
@click.option("--count", "-n", default=100, help="Number of configs")
@click.option(
    "--platform", "-p", default="cisco_ios",
    type=click.Choice(["cisco_ios", "junos", "arista_eos"]),
)
@click.option("--invalid-ratio", default=0.3, help="Fraction of invalid configs")
@click.option("--output", "-o", required=True, help="Output file path")
@click.option(
    "--format", "-f", "fmt", default="jsonl",
    type=click.Choice(["json", "jsonl", "csv"]),
)
@click.option("--seed", "-s", default=None, type=int, help="Random seed")
def dataset(count: int, platform: str, invalid_ratio: float, output: str,
            fmt: str, seed: int | None) -> None:
    """Generate a training dataset."""
    records = build_dataset(
        count=count, platform=platform, invalid_ratio=invalid_ratio, seed=seed,
    )
    if fmt == "json":
        export_json(records, output)
    elif fmt == "jsonl":
        export_jsonl(records, output)
    elif fmt == "csv":
        export_csv(records, output)
    click.echo(f"Generated {len(records)} configs to {output}")


@cli.command()
@click.option(
    "--type", "-t", "topo_type", default="spine-leaf",
    type=click.Choice(["spine-leaf", "three-tier"]),
)
@click.option(
    "--platform", "-p", default="cisco_ios",
    type=click.Choice(["cisco_ios", "junos", "arista_eos"]),
)
@click.option("--seed", "-s", default=None, type=int, help="Random seed")
def topology(topo_type: str, platform: str, seed: int | None) -> None:
    """Generate a multi-device topology."""
    gen = TopologyGenerator(seed=seed)
    if topo_type == "spine-leaf":
        topo = gen.generate_spine_leaf(platform=platform)
    else:
        topo = gen.generate_three_tier(platform=platform)

    click.echo(f"Topology: {topo_type}")
    click.echo(f"Devices: {len(topo.devices)}")
    click.echo(f"Links: {len(topo.links)}")
    for dev in topo.devices:
        click.echo(f"  {dev.hostname:20s} role={dev.role:15s} loopback={dev.loopback_ip}")


@cli.command("list-mutations")
def mutations_cmd() -> None:
    """List available mutation types."""
    for m in list_mutations():
        click.echo(f"  {m.name:25s} [{m.severity:8s}] [{m.category:10s}] {m.description}")
