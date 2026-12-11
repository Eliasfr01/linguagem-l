# 02 — `linguagem_l/modelos.py`

Define só estruturas de dados e constantes; nada é executado aqui. Os demais
módulos importam daqui.

## Constantes de tipo

```python
INC, DEC, NOP, IF            # instruções PRIMITIVAS (o interpretador só entende estas)
GOTO, ZERO, ASSIGN, ADD      # MACROS (só existem no código-fonte)
```

## `ErroDeSintaxe`

Exceção (subclasse de `ValueError`) usada pelo parser e pelo expansor de
macros. A mensagem sempre cita a linha do arquivo, p. ex.
`linha 3: comando desconhecido: 'lixo'`.

## `eh_interna(nome)` e `chave_variavel(nome)`

* Variáveis e rótulos criados pelas macros contêm `#` (`Z#1`, `#R3`). O usuário
  não consegue escrever `#` em um nome (é comentário), então nunca colidem.
  `eh_interna` reconhece esses nomes; o modo `-snap` os esconde.
* `chave_variavel` ordena variáveis para exibição: `X1, X2, ... , Y, Z1, Z2, ...`
  e por último as temporárias `Z#1, Z#2, ...` (ordem numérica, não alfabética:
  `X2` vem antes de `X10`).

## `Linha` (dataclass imutável)

Uma linha do **código-fonte** já interpretada, ainda possivelmente com macro.

| Campo | Conteúdo |
|---|---|
| `numero` | número da linha no arquivo |
| `texto` | texto original sem comentário (usado para exibir no `-snap`) |
| `rotulos` | rótulos que marcam a linha, já normalizados (`A` → `A1`) |
| `tipo` | `INC`, `DEC`, `NOP`, `IF`, `GOTO`, `ZERO`, `ASSIGN` ou `ADD` |
| `var` | variável de destino (ou testada, no `IF`) |
| `fonte1`, `fonte2` | operandos de `ASSIGN` (um) e `ADD` (dois) |
| `destino` | rótulo de desvio (`IF` e `GOTO`) |

## `Instrucao`

Uma instrução **primitiva**, depois da expansão.

| Campo | Conteúdo |
|---|---|
| `tipo` | `INC`, `DEC`, `NOP` ou `IF` |
| `var` | variável afetada/testada |
| `rotulos` | rótulos que apontam para ela (pode haver mais de um: `[A1] [#R7] ...`) |
| `destino` | só `IF`: nome do rótulo de destino |
| `linha` | linha do fonte que a originou (liga a primitiva à linha para o `-snap`) |
| `alvo` | só `IF`: índice (1..n+1) do destino, calculado em `Programa` |

`Instrucao.texto()` devolve algo como `[A1] IF X1 != 0 GOTO B1` (usado em
`--expandir`).

## `Programa`

O programa pronto para executar. Recebe três campos:

* `instrucoes`: a lista de `Instrucao` (só primitivas);
* `variaveis_fonte`: as variáveis que aparecem no código-fonte;
* `linhas_fonte`: `dict` número da linha → texto do comando, usado pelo `-snap`
  para mostrar o comando original (e não as primitivas).

E calcula mais quatro dados em `__post_init__`:

* **`rotulos`** (`dict` rótulo → índice): guarda o **menor** índice de cada rótulo
  (`setdefault` ao percorrer em ordem). É a regra "j é o menor número tal que a
  j-ésima instrução é rotulada com L" do caso 4.2.
* **`alvo` de cada `IF`**: `rotulos.get(destino, n + 1)`. Rótulo inexistente
  vira `n + 1`, ou seja, **parar**. Calcular uma vez aqui evita buscar no
  dicionário a cada passo da execução.
* **`variaveis`**: todas as variáveis que ocorrem (mais `Y`, sempre presente),
  ordenadas. Define quais equações `V = m` existem em cada estado.
* **`tamanho_grupo`**: quantas primitivas cada linha do fonte gerou. O modo `-snap`
  usa isso para tratar uma macro como **um** comando.
* **`tamanho`** (propriedade): `len(instrucoes)` — o "tamanho do programa" dos
  slides, contado **depois** da expansão (em instruções primitivas).
