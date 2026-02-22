"""Tests for mutations."""
from netsynth.mutations import apply_mutation, list_mutations, MUTATION_TYPES
from netsynth.templates.cisco_ios import generate_full_config


class TestMutations:
    def test_list_mutations(self):
        muts = list_mutations()
        assert len(muts) == len(MUTATION_TYPES)

    def test_plaintext_password(self):
        config = generate_full_config()
        mutated, mut = apply_mutation(config, "plaintext_password")
        assert "enable password" in mutated
        assert mut.name == "plaintext_password"

    def test_snmp_public(self):
        config = generate_full_config()
        mutated, _ = apply_mutation(config, "snmp_public")
        assert "public RW" in mutated

    def test_telnet_enabled(self):
        config = generate_full_config()
        mutated, _ = apply_mutation(config, "telnet_enabled")
        assert "telnet" in mutated

    def test_missing_no_shut(self):
        config = generate_full_config()
        original_count = config.count("no shutdown")
        mutated, _ = apply_mutation(config, "missing_no_shut")
        assert mutated.count("no shutdown") < original_count

    def test_missing_ntp(self):
        config = generate_full_config()
        mutated, _ = apply_mutation(config, "missing_ntp")
        assert "ntp server" not in mutated

    def test_weak_vty_acl(self):
        config = generate_full_config()
        mutated, _ = apply_mutation(config, "weak_vty_acl")
        assert "transport input all" in mutated

    def test_random_mutation(self):
        config = generate_full_config()
        mutated, mut = apply_mutation(config)
        assert mut.name in [m.name for m in MUTATION_TYPES]

    def test_unknown_mutation(self):
        config = generate_full_config()
        try:
            apply_mutation(config, "nonexistent")
            assert False, "Should have raised"
        except ValueError:
            pass

    def test_all_mutations_applicable(self):
        """Ensure every mutation can be applied without error."""
        config = generate_full_config()
        for mut in MUTATION_TYPES:
            mutated, m = apply_mutation(config, mut.name)
            assert isinstance(mutated, str)
            assert m.name == mut.name
