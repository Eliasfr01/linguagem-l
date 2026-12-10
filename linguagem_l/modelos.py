from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# instruções primitivas
# V <- V + 1
INC = "INC"
# V <- V - 1
DEC = "DEC"
# V <- V
NOP = "NOP"
# IF V != 0 GOTO L 
IF = "IF"

# macros
# GOTO L
GOTO = "GOTO"
# V <- 0
ZERO = "ZERO"
# V <- W
ASSIGN = "ASSIGN"
# V <- W + U
ADD = "ADD"

class ErroDeSintaxe(ValueError):
    """Erro ao ler/expandir."""

def eh_interna(nome: str) -> bool:
    return "#" in nome

def chave_variavel(nome: str) -> Tuple[int, int]:
    if eh_interna(nome):
        return (3, int(nome.split("#")[1]))
    indice = int(nome[1:]) if len(nome) > 1 else 1
    return ({"X": 0, "Y": 1, "Z": 2}[nome[0]], indice)

@dataclass(frozen=True)
class Linha:
    numero: int
    texto: str
    rotulos: Tuple[str, ...]
    tipo: str
    var: Optional[str] = None
    fonte1: Optional[str] = None
    fonte2: Optional[str] = None
    destino: Optional[str] = None

@dataclass
class Instrucao:
    tipo: str
    var: str
    rotulos: Tuple[str, ...] = ()
    destino: Optional[str] = None
    linha: int = 0
    alvo: int = 0

    def texto(self) -> str:
        prefixo = "".join("[%s] " % r for r in self.rotulos)
        v = self.var
        if self.tipo == INC:
            corpo = "%s <- %s + 1" % (v, v)
        elif self.tipo == DEC:
            corpo = "%s <- %s - 1" % (v, v)
        elif self.tipo == NOP:
            corpo = "%s <- %s" % (v, v)
        else:
            corpo = "IF %s != 0 GOTO %s" % (v, self.destino)
        return prefixo + corpo

@dataclass
class Programa:
    instrucoes: List[Instrucao]
    variaveis_fonte: List[str]
    linhas_fonte: Dict[int, str]
    rotulos: Dict[str, int] = field(init=False)
    variaveis: List[str] = field(init=False)
    tamanho_grupo: Dict[int, int] = field(init=False)

    def __post_init__(self) -> None:
        n = len(self.instrucoes)
        self.rotulos = {}
        for indice, ins in enumerate(self.instrucoes, start=1):
            for r in ins.rotulos:
                self.rotulos.setdefault(r, indice)

        variaveis = set(self.variaveis_fonte) | {"Y"}
        self.tamanho_grupo = {}
        for ins in self.instrucoes:
            variaveis.add(ins.var)
            self.tamanho_grupo[ins.linha] = self.tamanho_grupo.get(ins.linha, 0) + 1
            if ins.tipo == IF:
                ins.alvo = self.rotulos.get(ins.destino, n + 1)
        self.variaveis = sorted(variaveis, key=chave_variavel)

    @property
    def tamanho(self) -> int:
        return len(self.instrucoes)
