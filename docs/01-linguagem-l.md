# 01 — A Linguagem L (resumo da teoria dos slides)

Este arquivo resume os slides `Teoria_da_computacao-6.pdf` (a linguagem) e
`Teoria_da_computacao-7.pdf` (definições formais) e indica onde cada ideia
aparece no código.

## 1. A linguagem

L trabalha só com **números naturais** (inteiros não-negativos). Um programa é
uma **lista de instruções**. Há três instruções:

| Instrução | Efeito |
|---|---|
| `V ← V + 1` | incrementa V em 1 |
| `V ← V − 1` | se V = 0 permanece 0; senão decrementa em 1 |
| `IF V ≠ 0 GOTO L` | se V ≠ 0 pula para a instrução marcada L; senão vai para a próxima |

Os slides da aula 7 acrescentam a quarta, `V ← V` (não faz nada). A razão usual
é ter uma instrução "neutra" onde se possa pendurar um rótulo sem mexer no
estado; os slides apenas levantam a pergunta ("Por quê?").

### Variáveis e rótulos

* **Entrada:** `X1, X2, X3, ...`
* **Saída:** `Y`
* **Locais:** `Z1, Z2, Z3, ...`
* **Rótulos (labels):** `A1 B1 C1 D1 E1 A2 B2 C2 D2 A3 ...`

Nos exemplos, `X` é abreviação de `X1`, `Z` de `Z1` e `A` de `A1`.

Se `IF V ≠ 0 GOTO L` desvia para um rótulo que **não existe no programa**, o
programa para (é isso que `GOTO E` faz nos slides: `E` é o rótulo "de saída").

## 2. Macros

Uma **macro** é uma abreviação para um trecho de programa. A primeira:

```text
Z ← Z + 1
IF Z ≠ 0 GOTO L        ≡     GOTO L
```

Depois do `Z ← Z + 1`, Z nunca é zero, então o desvio sempre acontece.
As demais macros dos slides (ver [04-macros.md](04-macros.md)):

* `V ← 0` — `[L] V ← V − 1 ; IF V ≠ 0 GOTO L`
* `V ← V'` — atribuição que **preserva V'** (usa uma local Z como cópia)
* `V ← V' + V''` — soma (programa do slide 38)

Para usar um programa como macro: variáveis locais e rótulos internos são
**novos** (não colidem com o programa principal) e o rótulo de saída `E` é
trocado por um rótulo que cai na instrução logo depois da macro (slides 33–36).

## 3. Definições formais (slides da aula 7)

| Conceito | Definição | No código |
|---|---|---|
| **Tamanho** | tamanho da lista de instruções | `Programa.tamanho` |
| **Estado** σ | lista de equações `V = m`, uma por variável do programa | `Estado` (dict) |
| **Snapshot** | par `(i, σ)`, `1 ≤ i ≤ n+1`; `i = n+1` é "parar" | `Snapshot` |
| **Terminal** | snapshot com `i = n+1` | `eh_terminal` |
| **Sucessor** | casos 1–4 abaixo | `sucessor` / `passo` |
| **Computação** | `s1, s2, ..., sk` com `s(i+1)` sucessor de `s(i)` e `sk` terminal | `computacao` |
| **Estado inicial** | `X1 = r1, ..., Xm = rm, Y = 0`, demais variáveis 0 | `estado_inicial` |
| **ψ(r1..rm)** | valor de Y em `sk`; **indefinido** se a sequência for infinita | `Resultado.saida` (`None` = ↑) |

### Sucessor de `(i, σ)` (não-terminal)

1. `V ← V + 1`: `j = i + 1`; `τ` = σ com `V = m + 1`.
2. `V ← V − 1`: `j = i + 1`; `τ` = σ com `V = m − 1` se `m ≠ 0`; senão `τ = σ`.
3. `V ← V`: `j = i + 1`; `τ = σ`.
4. `IF V ≠ 0 GOTO L`: `τ = σ` e
   * 4.1 se `V = 0`: `j = i + 1`;
   * 4.2 se `V ≠ 0`: `j` é o **menor** índice cuja instrução é rotulada L; se
     nenhuma for, `j = n + 1` (o programa para).

## 4. Funções computáveis

* ψ é a função **computada** por P.
* Uma função g é **parcialmente computável** se existe P com `g = ψ_P` (onde g
  não está definida, P não para).
* Uma função é **computável** se é parcialmente computável **e total**.
* Parcialmente computável = *parcialmente recursiva*; computável = *recursiva*.

O exemplo do slide 45, `g(x1, x2) = x1 − x2` se `x1 ≥ x2` e **indefinida**
(`↑`) se `x1 < x2`, é parcial. No interpretador, "indefinido" significa que a
execução **não termina**: o programa fica em laço e precisa ser interrompido
(ver [05-interpretador.md](05-interpretador.md)).
