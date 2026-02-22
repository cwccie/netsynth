"""Config templates for different vendors."""
from netsynth.templates import cisco_ios, junos, arista_eos

VENDOR_GENERATORS = {
    "cisco_ios": cisco_ios.generate_full_config,
    "junos": junos.generate_full_config,
    "arista_eos": arista_eos.generate_full_config,
}
