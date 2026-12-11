# 05 — `linguagem_l/interpretador.py`

Executa um `Programa` (só primitivas). Segue literalmente as definições
formais dos slides da aula 7 (ver [01-linguagem-l.md](01-linguagem-l.md)).

## Tipos

* `Estado` = `dict` variável → valor (σ).
* `Snapshot(i, sigma)` — descrição instantânea; `i` é a **próxima** instrução a
  executar, de 1 até n+1 (n+1 = parar).
* `Resultado(saida, estado, passos, terminou)` — fim de uma execução. `saida` é
  o valor de Y, ou `None` quando indefinido.
* `EventoPasso` — o que o observador recebe (usado pelo `-snap`).

## Estado inicial

```python
estado_inicial(programa, [r1, ..., rm])
```

Cria `X1 = r1, ..., Xm = rm`, `Y = 0` e todas as demais variáveis do programa
com 0 (slide 27). Entradas além das que o programa usa (por exemplo
`X4` em `10 100 7 8` com um programa que só usa X1 e X2) também entram no
estado, para o `-snap` mostrar tudo o que foi informado. Entrada negativa levanta
`ValueError`: em L só existem naturais.

## `passo(programa, i, sigma)` — o coração

Executa a i-ésima instrução **alterando `sigma` no lugar** e devolve o novo `i`.
São os casos 1–4 do sucessor:

| Tipo | O que faz | Próximo `i` |
|---|---|---|
| `INC` | `sigma[V] += 1` | `i + 1` |
| `DEC` | `sigma[V] -= 1` só se `sigma[V] != 0` | `i + 1` |
| `NOP` | nada | `i + 1` |
| `IF` | nada no estado | `i + 1` se `sigma[V] == 0`; senão `ins.alvo` |

`ins.alvo` já foi calculado em `Programa` como o **menor** índice do rótulo, ou
`n + 1` se o rótulo não existe (ver [02-modelos.md](02-modelos.md)).

## Versão formal (funcional)

* `sucessor(programa, s)` — função **pura**: copia o estado, aplica `passo` na
  cópia e devolve um novo `Snapshot`. Recusa snapshot terminal.
* `eh_terminal(programa, s)` — `s.i == n + 1`.
* `computacao(programa, entradas, limite=None)` — gerador de `s1, s2, ..., sk`:
  a computação como definida nos slides. Com `limite`, corta uma computação
  infinita depois de tantos sucessores.

É ótima para estudar, porque espelha a definição dos slides, mas copia o dicionário a cada passo.

## Versão rápida: `executar`

```python
executar(programa, entradas, limite=LIMITE_PADRAO, observador=None, por_linha=False)
```

Faz o mesmo laço, mas modificando o estado no lugar (sem cópias), o que importa
em programas com milhões de passos (a multiplicação 10 × 100 executa ~1,56
milhão de primitivas, em ~0,25 s). Usa **a mesma função `passo`**, então a
semântica é uma só: `executar` e `computacao` dão o mesmo estado final e o
mesmo número de passos.

### Limite de passos e "indefinido"

Se a computação for infinita, ψ é **indefinido** (↑). Não existe como decidir
isso em geral (é o problema da parada). `executar` tem o parâmetro `limite`,
cujo padrão é `LIMITE_PADRAO = float("inf")`: **sem limite**. Nenhum número é
maior ou igual a infinito, então o teste `passos >= limite` nunca dispara e um
programa que diverge executa até ser interrompido (`Ctrl+C`).

Se for passado um limite finito (`--max-passos N` na linha de comando, ou
`limite=N` ao chamar `executar`) e ele for atingido, `executar` devolve
`Resultado(saida=None, terminou=False)`.

**Limitação atual:** o `main()` de `cli.py` não testa `resultado.terminou`; ao
receber `saida = None`, o `print("Y = %d" % resultado.saida)` falha com
`TypeError`. Quem usa `executar`/`calcular` diretamente em Python recebe o
`None` normalmente e pode tratá-lo.

Exemplo de programa que diverge: um arquivo com a única linha `[A] GOTO A`.
A macro `GOTO` vira `Z#1 <- Z#1 + 1` e `IF Z#1 != 0 GOTO A`, que volta para o
início sempre. Não dá para detectar o laço por "estado repetido": o `GOTO`
incrementa uma variável temporária a cada volta, e por isso o estado nunca se
repete.

### Observador e modo por linha

`observador(ev)` é chamado após cada primitiva executada (`por_linha=False`) ou
após cada **linha do fonte** (`por_linha=True`). O estado em `ev.sigma` é o
estado "vivo": quem quiser guardá-lo deve copiá-lo (`dict(ev.sigma)`).

Uma linha do fonte pode ter virado várias primitivas (as macros). `_fecha_linha`
decide quando a linha terminou: ela termina depois de uma primitiva se

* a linha gerou **uma só** primitiva (cada execução dela já é um passo), ou
* a próxima instrução é `n + 1` (fim), ou
* a próxima instrução pertence a **outra** linha do fonte.

Assim, `Y <- X1` (17 primitivas) é mostrado como um único passo no `-snap`, com
o estado já depois da atribuição; `--expandir` mostra as 17 primitivas.

## `calcular(programa, entradas, limite)`

Atalho para ψ: devolve o valor de Y ou `None`.
