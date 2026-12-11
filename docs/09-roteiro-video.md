# 09 — Roteiro sugerido para o vídeo (máx. 10 minutos)

A atividade exige: link do GitHub/Bitbucket com o código, **um vídeo de no
máximo 10 minutos** apresentando o código, descrevendo as linhas e executando
exemplos, e **todos os membros do grupo devem aparecer apresentando**
(equipe de até 3 pessoas). A entrega é pelo SIGAA, até 10/12/2026.

Este roteiro é só uma sugestão de divisão para 3 pessoas; ajuste ao seu grupo.

| Tempo | Quem | O que mostrar |
|---|---|---|
| 0:00–1:00 | Pessoa 1 | O que é a Linguagem L: 3 instruções (+ `V ← V`), variáveis `X`/`Y`/`Z`, rótulos, macros. Mostrar [01-linguagem-l.md](01-linguagem-l.md) ou um slide. |
| 1:00–2:30 | Pessoa 1 | `modelos.py` e `parser.py`: como o texto vira `Linha`; normalização (`X` → `X1`); erros com número de linha. |
| 2:30–4:30 | Pessoa 2 | `macros.py`: `GOTO`, `V <- 0`, `V <- W`, soma. Mostrar `--expandir` com `exemplos/zerar.l`; explicar variáveis/rótulos novos e o rótulo de saída; por que `Y <- X1 + Y` dá erro. |
| 4:30–6:30 | Pessoa 2 | `interpretador.py`: estado, snapshot `(i, σ)`, função `passo` (4 casos), `executar` e o observador por linha. |
| 6:30–8:30 | Pessoa 3 | Demonstração: `python main.py exemplos/soma.l 10 100`; `python main.py exemplos/multiplicacao.l 10 100`; `-snap exemplos/soma.l 2 3` comentando uma linha de snapshot (número do passo, linha do arquivo, comando, estado depois). |
| 8:30–9:30 | Pessoa 3 | Casos com zero: `soma.l 0 5` → `Y = 5` e `multiplicacao.l 7 0` → `Y = 0`. Opcional: um arquivo de uma linha, `[A] GOTO A`, para mostrar um programa que não termina (função parcial) e interromper com `Ctrl+C`. |
| 9:30–10:00 | Todos | Fechamento e link do repositório. |

Dicas:

* Deixe o terminal na pasta do projeto, com fonte grande.
* Para o `-snap`, use entradas pequenas (`2 3`); com `10 100` a saída é longa.
* Na demonstração do programa que não termina, não use `--max-passos` com o
  código atual: ao estourar o limite o programa termina com erro (veja
  [06-cli.md](06-cli.md)).
* Ensaie com cronômetro: 10 minutos passam rápido.
