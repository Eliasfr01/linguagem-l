# 07 — Programas de exemplo (`exemplos/`)

A pasta tem seis programas. Os arquivos `.l` não têm comentários; a explicação
está aqui. Cinco vêm dos slides; `zerar.l` foi escrito para demonstrar a macro
`V <- 0`.

| Arquivo | Slide | Função computada | Exemplo |
|---|---|---|---|
| `soma.l` | 38 | `x1 + x2` | `python main.py exemplos/soma.l 10 100` → `Y = 110` |
| `multiplicacao.l` | 40 | `x1 × x2` | `python main.py exemplos/multiplicacao.l 10 100` → `Y = 1000` |
| `dobro.l` | 42 | `2 × x1` | `... 5` → `Y = 10` |
| `copia_preservando.l` | 26 | `Y ← X` e X **preservado** | `... 6` → `Y = 6` |
| `atribuicao_manual.l` | 32 | `Y ← X1` escrito por extenso | `... 6` → `Y = 6` |
| `zerar.l` | 28–31 (só a macro) | sempre `0` (usa `V <- 0`) | `... 4` → `Y = 0` |

Só `soma.l` e `multiplicacao.l` são pedidos pela atividade. Os outros quatro
são extras.

## Comentários sobre cada um

### `soma.l` e `multiplicacao.l` (os pedidos pela atividade)

`soma.l`: `Y ← X1` e `Z ← X2` (macro de atribuição); depois, enquanto `Z ≠ 0`,
faz `Z ← Z − 1; Y ← Y + 1`. O `GOTO E` sai do laço: `E` não existe no programa,
então o programa **para**.

`multiplicacao.l`: repete X2 vezes a soma `Z1 ← X1 + Y; Y ← Z1`. Usa `Z2` como
contador (copiado de X2 para não perder X2). O motivo de passar por `Z1` está
em [04-macros.md](04-macros.md) (slides 41–42). Como cada iteração roda uma
soma inteira, o custo cresce quase com o **quadrado** dos valores: 10 × 100
executa cerca de 1,56 milhão de instruções primitivas (1 560 315, em ~0,3 s).

### `dobro.l`

Resposta à pergunta do slide 42: o que o programa abaixo computa?
`Y ← X1; Z ← Y; ...` — aqui o `Y` que deveria ser somado já foi apagado por
`Y ← X1`, então `Z ← Y` copia o próprio `x1` e o laço soma `x1` a `x1`:
resultado `2·x1`. É o que aconteceria com a macro
`Y ← X1 + Y` expandida ingenuamente, por isso o interpretador a rejeita.

### `copia_preservando.l` e `atribuicao_manual.l`

O primeiro (slide 26) copia X em Y **e devolve X**: o laço `[A]/[B]` move X para
Y e Z; o laço `[C]/[D]` devolve Z para X. É o programa que, parametrizado, vira
a macro `V ← V'`. O segundo (slide 32) é o mesmo programa com `V = Y`,
`V' = X1` e a linha `Y <- 0` no início.

### `zerar.l`

Demonstra a macro `V ← 0` (slides 28–31): `Y <- X1` seguido de `Y <- 0`. Os
slides mostram só o trecho da macro; o programa de duas linhas foi escrito aqui.
Com `python main.py --expandir exemplos/zerar.l 1` dá para ver as 19
instruções primitivas em que ele se transforma.

## Escrevendo seus próprios programas

Qualquer arquivo `.l` funciona. Para testar uma ideia rapidamente em Python:

```python
from linguagem_l import carregar, executar
programa = carregar("Y <- X1 + X2")
print(executar(programa, [3, 4]).saida)   # 7
```
