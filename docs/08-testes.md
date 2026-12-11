# 08 — Testes (`testes/`)

Usam apenas `unittest` (biblioteca padrão). Para rodar tudo, na pasta do
projeto:

```bash
python -m unittest            # resumo
python -m unittest -v         # um teste por linha
```

São 60 testes, ~0,6 s no total. **Nota:** com o código atual, 3 deles (todos em
`test_cli.py`) falham porque ainda usam o comportamento antigo da linha de
comando — veja a seção `test_cli.py` abaixo. Os outros 57 passam.

## `test_parser.py` — leitura do código

* `+1`, `-1` e `V <- V` viram `INC`, `DEC` e `NOP` (com e sem espaços).
* Símbolos dos slides: `←`, `−`, `≠`, o "≠" com barra combinante (como o PDF
  copia), `SE`, `<>`, minúsculas.
* Normalização `X` → `X1`, `Z` → `Z1`, `A` → `A1`.
* Rótulo sozinho na linha vale para a instrução seguinte; vários rótulos na
  mesma linha.
* Comentários e linhas em branco não geram instruções e a numeração de linhas
  é preservada.
* Macros reconhecidas (`GOTO`, `V <- 0`, `V <- W`, `V <- W + U`).
* Erros: comandos inexistentes, `Y <- X1 + 1`, `Y <- Y - X1`, variável ou
  rótulo inválido, `==`, `Y <- 5`, `*`; e a mensagem de erro cita a linha.

## `test_macros.py` — expansão

* Depois de `expandir` só restam primitivas; `GOTO` vira exatamente 2
  instruções que usam a mesma variável nova.
* Comportamento: `GOTO` pula instruções; `GOTO` para rótulo inexistente
  encerra; `V <- 0`; atribuição copia **e preserva** a origem, sobrescreve o
  destino, e `V <- V` vira `NOP`; macro como **última** linha para
  corretamente; rótulo do usuário na linha de uma macro é alvo válido de
  desvio.
* Soma: caso geral, zeros, destino = 1º operando, mesmo operando duas vezes.
* `Y <- X1 + Y` é **rejeitado** (pergunta dos slides 41–42) com mensagem que
  cita a linha.
* Temporárias de macros diferentes não colidem.

## `test_interpretador.py` — semântica formal

* Estado inicial: `X_i = r_i`, `Y = 0`, demais 0; entradas extras viram
  variáveis; entrada negativa é rejeitada.
* **Sucessores do slide 25** passo a passo no programa de identidade
  (`i = 1 → 4 → 5 → ... → 7 → 1`), e o snapshot original não é alterado
  (função pura).
* Casos da definição: `V ← V − 1` em zero não muda; `IF` com V = 0 segue;
  `IF` para rótulo inexistente leva a `n + 1` (snapshot terminal); **rótulo
  repetido usa o menor índice**; snapshot terminal não tem sucessor.
* Computação: termina em snapshot terminal (e só o último é terminal); a
  computação infinita respeita o limite.
* Execução: limite de passos ⇒ `terminou = False` e `saida = None`; programa
  vazio para na hora com `Y = 0`.
* **Conferência cruzada**: para vários programas e entradas aleatórias,
  `executar` (rápido) e `computacao` (formal) dão o mesmo estado final e o
  mesmo número de passos — e concordam sobre quando **não** terminam.
* Observador: por instrução e por linha (uma macro conta como um único
  passo e o estado mostrado é o de depois da macro).

## `test_exemplos.py` — os programas dos slides

Roda cada arquivo de `exemplos/` em muitas entradas pequenas e compara com a
função esperada: soma e multiplicação (todos os pares 0..6), os casos do
enunciado (`10 100` → 110 e 1000), identidade, a função com defeito do slide 14
(`f(0) = 1`), cópia que preserva X, atribuição manual, o dobro do slide 42,
`zerar`, e a função **parcial** do slide 45 (`x1 − x2` se `x1 ≥ x2`; caso
contrário não termina no limite).

## `test_cli.py` — linha de comando

Testes que continuam válidos:

* Saídas `Y = 110` e `Y = 1000`.
* Arquivo inexistente e erro de sintaxe → código 1 e mensagem em `stderr`
  (com a linha do erro).
* Entrada não numérica ou negativa → código 2.
* `--expandir` imprime o programa expandido.

Testes **desatualizados** em relação à CLI atual (falham hoje):

| Teste | Por que falha |
|---|---|
| `test_verbose_um_snapshot_por_linha` | chama `-v`, que não existe mais (a opção é `-snap`); também procura linhas que começam com `[`, formato antigo |
| `test_verbose_duplo_mostra_primitivas_e_temporarias` | chama `-vv`, que foi removido (e as temporárias `Z#n` nunca mais são mostradas) |
| `test_divergencia_retorna_2` | espera código 2 e a palavra "indefinido", mas o `main()` atual não trata o limite de passos e dá `TypeError` |

Para voltar a ter todos os testes passando, o primeiro deve usar `-snap` e
conferir as linhas no formato atual (`   1 linha 1   Y <- X1   X1 = 3, Y = 3`),
o segundo pode ser removido, e o terceiro depende de reintroduzir o tratamento
de `resultado.terminou` em `cli.py` (ou ser removido).
