# Tratador de Dados (`tratador_dados.py`)

Módulo utilitário em Python para aplicar transformações declarativas em **strings**, **listas** e **dicionários** usando dicionários Python ou payloads em **JSON**.

## Como funciona

A função principal **`aplicar_tratamento(instrucoes, dado=None)`** atua como um roteador:

1. Se `instrucoes` for uma `str`, faz o parse com `json.loads(...)`.
2. Resolve o alvo a ser tratado (`dado` passado diretamente ou `instrucoes["dado"]`).
3. Identifica o tipo do dado (pelo campo `"tipo"` ou pelo tipo Python nativo de `valor`).
4. Delega para a função interna correspondente:
   - `_tratar_string` (`str`)
   - `_tratar_lista` (`list`)
   - `_tratar_dict` (`dict`)

## Parâmetros de entrada

### `aplicar_tratamento(instrucoes, dado=None)`

- **`instrucoes`** (`dict` | `str` JSON — obrigatório): estrutura com as opções de transformação e, opcionalmente, o campo `"dado"` e `"tipo"`.
- **`dado`** (qualquer tipo — opcional): valor alvo a ser transformado. Se informado, tem prioridade sobre `instrucoes.get("dado")`.

### Opções suportadas por tipo

#### Strings (`"tipo": "string"` ou `dado` do tipo `str`)
- `limpar_pontas` (`bool`): remove espaços/quebras de linha nas extremidades (`.strip()`).
- `substituir` (`dict[str, str]`): substitui ocorrências de cada chave pelo seu valor (`.replace()`).
- `minusculas` (`bool`): converte para minúsculas (`.lower()`).
- `maiusculas` (`bool`): converte para maiúsculas (`.upper()`).

#### Listas (`"tipo": "lista"` ou `dado` do tipo `list`)
- `opcoes_item` (`dict`): aplica regras de string em cada item da lista.
- `remover_vazios` (`bool`): remove `None` e strings vazias/só com espaços.
- `remover_duplicados` (`bool`): remove itens repetidos preservando a ordem.
- `fatiar` (`dict`): aplica slice `inicio:fim` com chaves opcionais `"inicio"` e `"fim"`.

#### Dicionários (`"tipo": "dict"` ou `dado` do tipo `dict`)
- `normalizar_chaves` (`bool`): padroniza chaves com `.strip().replace("_", " ").lower()`.
- `padroes` (`dict`): preenche chaves ausentes ou com valor `None`.
- `campos` (`dict`): aplica sub-instruções recursivas em chaves específicas do dicionário.

## Parâmetros de saída

- Retorna o **dado transformado** no tipo correspondente (`str`, `list`, `dict` ou o próprio `valor` caso não haja regra aplicável para o tipo).
- Não altera diretamente as estruturas originais passadas em `dado` (cria cópias ao tratar listas e dicionários, e strings são imutáveis em Python).
- Lança `ValueError` caso `instrucoes` não seja um `dict` nem uma string JSON válida após o `json.loads`.

## Exemplo de uso

```python
import json
from tratador_dados import aplicar_tratamento

payload = """
{
  "tipo": "dict",
  "dado": {
    "modelo": "  Gemini_Flash ",
    "tokens_entrada": 120
  },
  "padroes": {
    "tokens_saida": 0
  },
  "campos": {
    "modelo": {
      "limpar_pontas": true,
      "substituir": {"_": " "},
      "minusculas": true
    }
  }
}
"""

resultado = aplicar_tratamento(payload)
print(json.dumps(resultado, indent=2, ensure_ascii=False))
