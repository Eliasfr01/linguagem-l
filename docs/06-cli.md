# 06 — `linguagem_l/cli.py` e `main.py`

## `main.py`

Ponto de entrada de poucas linhas: chama `linguagem_l.cli.main()` e repassa o
código de saída. Também trata `BrokenPipeError`, para que algo como
`python main.py -snap ... | head` não imprima um traceback.

## Uso

```text
python main.py [-snap] [--max-passos N] [--expandir] programa.l [X1 X2 ...]
```

| Argumento | Efeito |
|---|---|
| `programa.l` | arquivo com o programa em L |
| `X1 X2 ...` | valores de entrada (naturais). `10 100 7 8` → X1 = 10, X2 = 100, X3 = 7, X4 = 8 |
| `-snap` | imprime o estado das variáveis após cada **linha** do programa (uma macro conta como 1 passo) |
| `--max-passos N` | limite de instruções primitivas (padrão: sem limite). Veja a **limitação** abaixo |
| `--expandir` | antes de executar, mostra o programa expandido (só instruções primitivas) |

Entradas que não são inteiros não-negativos são rejeitadas pelo `argparse`
(`_inteiro_nao_negativo`), com mensagem de uso e código de saída 2.

A opção `-snap` não tem mais as formas `-v`, `-vv` nem `--verbose`: usar
qualquer uma delas dá `unrecognized arguments`. Repetir `-snap` não muda nada
(a saída é a mesma de uma vez só).

## Saída

Sem `-snap`, só o resultado:

```text
$ python main.py exemplos/soma.l 10 100
Y = 110
```

Com `-snap`: o estado inicial, uma linha por comando executado e o resultado.

```text
$ python main.py -snap exemplos/soma.l 2 3
Estado inicial: X1 = 2, X2 = 3, Y = 0, Z1 = 0
   1 linha 1   Y <- X1                  X1 = 2, X2 = 3, Y = 2, Z1 = 0
   2 linha 2   Z <- X2                  X1 = 2, X2 = 3, Y = 2, Z1 = 3
   3 linha 3   IF Z != 0 GOTO A         X1 = 2, X2 = 3, Y = 2, Z1 = 3
   ...
  16 linha 4   GOTO E                   X1 = 2, X2 = 3, Y = 5, Z1 = 0
Y = 5
```

Cada linha de passo traz, nesta ordem:

1. o **número do passo** (1, 2, ...);
2. `linha N`: a **linha do arquivo** que foi executada (a contagem inclui
   comentários e linhas em branco, se houver). Em `soma.l`, `Y <- X1` é a
   linha 1; o passo 4 aparece como linha 5 porque a linha 4 (`GOTO E`) só roda
   no fim;
3. o **texto do comando** executado;
4. o **estado das variáveis depois** do comando (`X1 = 2, ..., Z1 = 3`).

Esse formato corresponde ao estado σ de um **snapshot** dos slides. As
entradas informadas (X1..Xm), `Y` e as variáveis que o programa escreve
aparecem; as variáveis temporárias criadas pelas macros (`Z#1`, `Z#2`, ...)
ficam sempre ocultas.

`--expandir` imprime o programa já sem macros, numerando as instruções
primitivas:

```text
$ python main.py --expandir exemplos/zerar.l 1
Programa expandido (tamanho 19):
   1  [#R6] Y <- Y - 1
   2  IF Y != 0 GOTO #R6
   3  [#R1] IF X1 != 0 GOTO #R2
   ...
```

## Erros

Arquivo inexistente ou erro de sintaxe: mensagem em `stderr` e código de saída 1.

```text
$ python main.py programa_ruim.l
Erro: linha 1: comando desconhecido: 'lixo'
```

## Códigos de saída

| Código | Significado |
|---|---|
| 0 | terminou normalmente |
| 1 | erro de arquivo ou de sintaxe (mensagem em `stderr`) |
| 2 | argumento inválido (tratado pelo `argparse`) |

## Programa que não termina (limitação atual)

O padrão de `--max-passos` é `LIMITE_PADRAO = float("inf")`, ou seja, sem limite:

* sem `--max-passos`, um programa que diverge (por exemplo, um arquivo com a
  única linha `[A] GOTO A`) **roda sem parar**; interrompa com `Ctrl+C`. Com
  `-snap` ele também imprime linhas sem parar;
* com `--max-passos N`, se o limite é atingido, `executar` devolve
  `saida = None`, mas o `main()` atual **não trata esse caso** e termina com
  `TypeError: %d format: a real number is required, not NoneType` na linha
  `print("Y = %d" % resultado.saida)`.

Para tratar o caso, bastaria testar `resultado.terminou` antes do `print`
final e mostrar uma mensagem como "Y = indefinido" (com código de saída 2).

## Detalhes de implementação

* `construir_parser()` monta o `argparse`. O `-snap` usa `action="count"` com
  `dest="verbose"`: o valor fica em `args.verbose` (0 sem a opção; 1 ou mais com ela).
  Como o código só testa `if args.verbose:`, qualquer valor maior que zero se
  comporta igual. Os textos de ajuda (`help=`) foram removidos, então `-h`
  lista as opções sem descrição. Por ser prefixo do nome, o `argparse` também
  aceita abreviações do `-snap` (por exemplo `-sna`).
* `main()` reconfigura `stdout`/`stderr` para UTF-8 (`reconfigure`), porque o
  console do Windows pode usar uma codificação sem os acentos de `instrução`
  ou os símbolos `←` de um programa.
* Fluxo: ler → `interpretar_arquivo` → `expandir` → (opcional `--expandir`) →
  montar a lista de variáveis visíveis → montar o observador se houver
  `-snap` → `executar(..., por_linha=True)` → imprimir `Y`.
* O observador é uma função local que fecha sobre `programa` e `nomes`; usa
  `programa.linhas_fonte[ev.instrucao.linha]` para o texto do comando e
  `_formatar_estado` para o estado.
* `por_linha=True` é passado sempre; só tem efeito quando há observador
  (ver [05-interpretador.md](05-interpretador.md)).
