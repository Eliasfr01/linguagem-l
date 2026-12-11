# 04 — `linguagem_l/macros.py`

Recebe a lista de `Linha` do parser e produz um `Programa` que contém **somente
instruções primitivas** (`INC`, `DEC`, `NOP`, `IF`). É onde as macros dos slides
viram código L de verdade. O interpretador não sabe o que é macro.

Função pública: `expandir(linhas) -> Programa`.

## Como a expansão funciona

A classe interna `_Emissor` vai acumulando instruções primitivas. Três
mecanismos implementam o que os slides 33–36 pedem de uma macro:

| Exigência dos slides | Implementação |
|---|---|
| "Z é novo e não interfere em outras macros" | `nova_var()` gera `Z#1`, `Z#2`, ... — uma por uso da macro |
| "A, B, C, D são novos" | `novo_rotulo()` gera `#R1`, `#R2`, ... |
| "O label E é substituído por um label que segue imediatamente após a macro" | `marcar(rotulo)` guarda o rótulo como **pendente**; o próximo `emitir` o coloca na instrução seguinte. Se a macro for a última linha, o rótulo fica sem instrução, e desviar para ele **para** o programa (n + 1) — que é o desejado |

Os rótulos escritos pelo usuário na linha da macro também entram como
pendentes, de modo que apontam para a **primeira** primitiva do trecho expandido.
Cada primitiva guarda em `Instrucao.linha` o número da linha do fonte de onde
veio.

Os nomes com `#` não podem ser digitados pelo usuário, então jamais colidem
com o programa.

## As macros

### `GOTO L` (`ir_para`) — slides 19–22

```text
Z <- Z + 1
IF Z != 0 GOTO L
```

2 instruções. Z é novo e fica sempre ≠ 0 depois do incremento.

### `V <- 0` (`zerar`) — slides 28–31

```text
[R] V <- V - 1
    IF V != 0 GOTO R
```

2 instruções. Decrementa até chegar a 0.

### `V <- W` (`atribuir`) — slides 26 e 32

```text
    V <- 0
[A] IF W != 0 GOTO B
    GOTO C
[B] W <- W - 1
    V <- V + 1
    Z <- Z + 1
    GOTO A
[C] IF Z != 0 GOTO D
    GOTO E            # E = instrução depois da macro
[D] Z <- Z - 1
    W <- W + 1
    GOTO C
```

17 instruções primitivas (os três `GOTO` internos são macros expandidas
recursivamente, e o `V <- 0` também). O laço `[A]..[B]` **move** W para V e
para Z; o laço `[C]..[D]` **devolve** Z para W. Resultado: V = W e W intacto.
Por isso é preciso a variável Z: ela guarda a cópia enquanto W é esvaziada.

Caso especial: `V <- V` vira a instrução nula `NOP` (é a quarta instrução
introduzida na aula 7).

### `V <- V1 + V2` (`somar`) — slides 37–38

```text
V <- V1
T <- V2           # T é uma variável nova
[B] IF T != 0 GOTO A
    GOTO E        # E = instrução depois da macro
[A] T <- T - 1
    V <- V + 1
    GOTO B
```

41 instruções primitivas (duas atribuições de 17, mais o laço). É exatamente o
programa da soma do slide 38.

#### Por que `Y <- X1 + Y` é rejeitado (slides 41–42)

Os slides perguntam: por que a multiplicação usa

```text
Z1 <- X1 + Y
Y  <- Z1
```

em vez de `Y <- X1 + Y`? Porque a macro começa com `V <- V1`: se V é o mesmo que
V2, o valor de V2 é **apagado antes de ser lido**. O slide 42 mostra o que
acontece: `Y <- X1; Z <- Y; ...` computa `2 · x1` (veja
[`exemplos/dobro.l`](../exemplos/dobro.l)).

O expansor protege contra esse erro: se o destino é igual ao 2º operando e
diferente do 1º, levanta `ErroDeSintaxe` sugerindo a variável auxiliar.

| Escrita | Resultado |
|---|---|
| `Z1 <- X1 + Y` | ok |
| `Y <- Y + X2` (destino = 1º operando) | ok: o `V <- V1` vira `NOP` |
| `Y <- X1 + X1`, `Y <- Y + Y` | ok |
| `Y <- X1 + Y` | **erro**: destrói Y antes de lê-lo |

## Fluxo de `expandir`

Para cada `Linha`: registra o número/texto da linha, marca os rótulos do
usuário como pendentes, anota as variáveis do fonte e despacha pelo `tipo`:
`INC/DEC/NOP/IF` emitem uma primitiva; `GOTO`, `ZERO`, `ASSIGN` e `ADD` chamam as
macros acima. No fim cria o `Programa` (que calcula rótulos, alvos dos `IF` e
a lista de variáveis — ver [02-modelos.md](02-modelos.md)).

Dá para ver o resultado da expansão com `python main.py --expandir programa.l`:

```text
Programa expandido (tamanho 19):
   1  [#R6] Y <- Y - 1
   2  IF Y != 0 GOTO #R6
   3  [#R1] IF X1 != 0 GOTO #R2
   ...
  18  [#R5] [#R7] Y <- Y - 1       <- duas marcas na mesma instrução
  19  IF Y != 0 GOTO #R7
```

(esse é `exemplos/zerar.l`: `Y <- X1` seguido de `Y <- 0`. A linha 18 mostra a
saída `#R5` da primeira macro caindo na 1ª instrução da segunda.)
