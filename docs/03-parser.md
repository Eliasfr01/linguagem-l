# 03 — `linguagem_l/parser.py`

Transforma o **texto** de um programa em uma lista de `Linha` (ver
[02-modelos.md](02-modelos.md)). Ainda não expande macros nem executa nada.

Funções públicas:

* `interpretar_texto(codigo)` — recebe uma string;
* `interpretar_arquivo(caminho)` — lê um arquivo UTF-8 (com ou sem BOM, comum no
  Bloco de Notas do Windows) e chama a anterior.

## Passo a passo de `interpretar_texto`

Para cada linha do texto:

1. **Remove comentário** (`#` até o fim da linha) e espaços nas pontas. Linha
   vazia é ignorada (mas a numeração continua contando, para as mensagens de
   erro e o `-snap` apontarem a linha certa do arquivo).
2. **Normaliza** (`_normalizar`): converte para maiúsculas e troca os símbolos
   copiados dos slides pelo equivalente ASCII:

   | Símbolo | Vira |
   |---|---|
   | `←` | `<-` |
   | `≠` e a barra combinante `U+0338` + `=` (como o PDF copia o "≠") | `!=` |
   | `−` e `–` (menos tipográfico) | `-` |

   Assim `[a] y ← y − 1` e `[A] Y <- Y - 1` são a mesma coisa.
3. **Rótulos iniciais**: enquanto a linha começar com `[A]`, `[B2]`, etc., guarda
   o rótulo e o remove do texto. Rótulos válidos: `A`–`E` seguidos de índice
   opcional. Rótulos que estavam **sozinhos** na linha anterior também valem
   para esta instrução (`pendentes`). Se o arquivo terminar com rótulo sozinho,
   ele apontaria "depois da última instrução" — que é o mesmo efeito de rótulo
   inexistente (parar) — e é descartado.
4. **Reconhece o comando** por expressões regulares (`_interpretar_instrucao`),
   na ordem abaixo.

## Reconhecimento dos comandos

Uma variável é `X`, `Z`, `Xn`, `Zn` (n ≥ 1) ou `Y`; um rótulo é `A`–`E` com
índice opcional.

| Padrão (depois de normalizar) | Resulta em |
|---|---|
| `IF V != 0 GOTO L` (ou `SE`, ou `<>`) | `IF` |
| `GOTO L` | `GOTO` (macro) |
| `V <- 0` | `ZERO` (macro) |
| `V <- V + 1` | `INC` |
| `V <- V - 1` | `DEC` |
| `V <- V` | `NOP` |
| `V <- W` (W ≠ V) | `ASSIGN` (macro) |
| `V <- W + U` | `ADD` (macro) |

Detalhes:

* A ordem importa: `V <- V + 1` é testado **antes** de `V <- W + U`, e o
  literal `1` não casa com o padrão de variável, então não há ambiguidade.
* `V <- W + 1` com W diferente de V **não** é aceito (L só tem `V <- V + 1`);
  idem para `- 1`. A mensagem de erro explica "exige a mesma variável dos dois
  lados".
* `_var` e `_rot` normalizam os nomes: `X` → `X1`, `Z` → `Z1`, `A` → `A1`.
  Isso garante, por exemplo, que `GOTO A` e `[A1]` sejam o mesmo rótulo.

## Erros

Qualquer linha que não case levanta `ErroDeSintaxe` com o número da linha e o
texto, por exemplo:

```text
Erro: linha 3: comando desconhecido: 'lixo'
Erro: linha 2: expressão não suportada à direita de '<-': 'Y <- 5'
```

Entradas como `Y <- 5` ou `Y <- X1 * X2` não existem em L e são rejeitadas
(só se zera com `V <- 0` e só se soma via macro).
