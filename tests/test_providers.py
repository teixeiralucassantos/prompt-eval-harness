from eval_harness.providers import EchoProvider, RuleBasedProvider


def test_echo_provider_returns_prompt_unchanged():
    assert EchoProvider().generate("qualquer coisa") == "qualquer coisa"


def test_rule_based_provider_matches_first_rule_case_insensitively():
    provider = RuleBasedProvider(rules=[(r"\bol[aá]\b", "Ola!")], default_response="?")
    assert provider.generate("ola, tudo bem?") == "Ola!"
    assert provider.generate("OLA") == "Ola!"


def test_rule_based_provider_falls_back_to_default():
    provider = RuleBasedProvider(rules=[(r"ola", "Ola!")], default_response="nao entendi")
    assert provider.generate("mensagem qualquer") == "nao entendi"


def test_rule_based_provider_respects_rule_order():
    provider = RuleBasedProvider(rules=[(r"a", "primeiro"), (r"a", "segundo")], default_response="?")
    assert provider.generate("abc") == "primeiro"
