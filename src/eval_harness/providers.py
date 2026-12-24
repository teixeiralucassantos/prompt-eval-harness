"""Provedores de geracao de texto: a interface que o harness avalia.

Qualquer funcao `str -> str` serve como provider (inclusive uma chamada
real a um LLM, que o usuario pluga aqui). Os dois providers deterministicos
abaixo existem para permitir rodar e testar o harness sem nenhuma API
paga.
"""
from __future__ import annotations

import re
from typing import Protocol


class ModelProvider(Protocol):
    def generate(self, prompt: str) -> str:
        ...


class EchoProvider:
    """Devolve o proprio prompt -- util para testar o encanamento do harness."""

    def generate(self, prompt: str) -> str:
        return prompt


class RuleBasedProvider:
    """Responde por casamento de padroes regex configuraveis, na ordem dada;
    sem nenhum padrao correspondente, devolve `default_response`.
    """

    def __init__(self, rules: list[tuple[str, str]], default_response: str = ""):
        self._rules = [(re.compile(pattern, re.IGNORECASE), response) for pattern, response in rules]
        self._default_response = default_response

    def generate(self, prompt: str) -> str:
        for pattern, response in self._rules:
            if pattern.search(prompt):
                return response
        return self._default_response
