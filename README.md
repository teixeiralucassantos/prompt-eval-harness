# Prompt Eval Harness

Framework de avaliação de prompts/LLM: roda um conjunto de casos de teste
contra qualquer provider de geração de texto, aplica métricas de
qualidade (scorers) configuráveis por caso, e detecta **regressão** entre
duas versões de prompt ou de modelo — o fluxo central de LLMOps que
ferramentas como LangSmith e MLflow Evaluate automatizam.

## Problema resolvido

Mudar um prompt "só um pouco" pode melhorar um caso e quebrar outros
silenciosamente. Sem um conjunto de casos de regressão versionado e
comparável, cada ajuste de prompt é um tiro no escuro. Este projeto
implementa esse ciclo: casos de teste declarativos → execução contra um
provider → scoring → persistência → diff entre execuções apontando
exatamente quais casos regrediram.

## Funcionalidades

- **Casos de teste em JSONL** (`cases.py`): cada linha é um caso
  independente, com o scorer e seus parâmetros declarados junto.
- **Scorers reais, implementados do zero** (`scorers.py`): `exact_match`,
  `contains_keywords`, `regex_match`, `levenshtein_similarity`
  (distância de edição via programação dinâmica) e `json_schema_match`
  (validação de tipo campo a campo, incluindo o cuidado de não deixar
  `bool` passar como `int`, já que em Python `bool` é subclasse de `int`).
- **Providers plugáveis** (`providers.py`): qualquer `generate(prompt) ->
  str` serve, inclusive uma chamada real a um LLM; inclui dois providers
  determinísticos (echo, baseado em regras) para rodar sem custo.
- **Motor de execução** (`runner.py`): aplica o scorer certo a cada caso,
  calcula taxa de acerto.
- **Persistência e diff de regressão** (`storage.py`, `report.py`):
  salva cada execução em SQLite; `diff_runs` compara duas execuções e
  separa regressões (passava, passou a falhar) de correções (falhava,
  passou a passar).
- **CLI** (`cli.py`): roda uma execução, salva com um `run_id`, e
  opcionalmente compara contra um `run_id` anterior.

## Arquitetura

```
src/eval_harness/
├── cases.py       # casos de teste (JSONL)
├── scorers.py       # metricas de avaliacao, implementadas do zero
├── providers.py        # interface plugavel de geracao de texto
├── runner.py              # executa os casos e aplica os scorers
├── report.py                 # resumo e diff de regressao entre execucoes
├── storage.py                   # persistencia das execucoes (SQLite)
└── cli.py                          # interface de linha de comando
```

Zero dependências de runtime.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

Arquivo `cases.jsonl`:

```json
{"case_id": "c1", "input": "ola, bom dia", "expected": ["ajudar"], "scorer": "contains_keywords"}
```

```bash
python -m eval_harness.cli \
  --cases cases.jsonl \
  --provider greeting-bot \
  --run-id v1 \
  --db evals.db

# depois de ajustar o prompt/modelo, comparar com a execucao anterior:
python -m eval_harness.cli \
  --cases cases.jsonl \
  --provider greeting-bot \
  --run-id v2 \
  --db evals.db \
  --compare-to v1
```

Código de saída: `0` tudo passou, `1` algum caso falhou (mas sem
regressão detectada), `3` houve regressão em relação à execução
comparada.

## Testes

```bash
pytest
```

Os testes validam cada scorer com valores conhecidos (incluindo casos de
distância de Levenshtein calculados à mão, e a armadilha
`bool`-é-subclasse-de-`int` no validador de JSON schema), o diff de
regressão com os três cenários (regressão, correção, caso presente só em
uma das execuções), a persistência round-trip em SQLite, e o CLI de
ponta a ponta incluindo a detecção real de regressão entre duas execuções
salvas.

## Limitações conhecidas

- Os scorers avaliam texto determinístico; para avaliação com um LLM como
  juiz (LLM-as-judge), seria necessário um scorer adicional que chama um
  segundo modelo — fora do escopo de custo zero deste projeto.
- `json_schema_match` valida só um nível de campos (sem aninhamento nem
  listas tipadas).

## Licença

MIT — ver [LICENSE](LICENSE).
