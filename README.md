# Linguagem L — interpretador em Python

Implementação da **Linguagem L**. O programa lê um código em L, lê os valores de entrada `X1, X2, ...`
pela linha de comando e executa, com a opção `-snap` de imprimir o estado das
variáveis após cada comando executado.


```text
$ python main.py exemplos/soma.l 10 100
Y = 110

$ python main.py exemplos/multiplicacao.l 10 100
Y = 1000

$ python main.py -snap exemplos/soma.l 2 3
Estado inicial: X1 = 2, X2 = 3, Y = 0, Z1 = 0
   1 linha 1   Y <- X1                  X1 = 2, X2 = 3, Y = 2, Z1 = 0
   2 linha 2   Z <- X2                  X1 = 2, X2 = 3, Y = 2, Z1 = 3
   3 linha 3   IF Z != 0 GOTO A         X1 = 2, X2 = 3, Y = 2, Z1 = 3
   4 linha 5   Z <- Z - 1               X1 = 2, X2 = 3, Y = 2, Z1 = 2
 ...
  16 linha 4   GOTO E                   X1 = 2, X2 = 3, Y = 5, Z1 = 0
Y = 5
```

## Estrutura do projeto

```text
main.py                     ponto de entrada (chama linguagem_l/cli.py)
linguagem_l/
  modelos.py                estruturas de dados (Linha, Instrucao, Programa)
  parser.py                 texto -> linhas (com macros)
  macros.py                 linhas -> instruções primitivas (expande macros)
  interpretador.py          snapshots, sucessor, computação, execução
  cli.py                    linha de comando (-snap, --max-passos, --expandir)
exemplos/                   programas em L (.l): soma, multiplicação e outros
```
