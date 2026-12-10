from dataclasses import dataclass
from typing import Callable, Dict, Iterator, List, Optional

from .modelos import DEC, INC, NOP, Programa

LIMITE_PADRAO = float("inf")

Estado = Dict[str, int]

@dataclass(frozen=True)
class Snapshot:

    i: int
    sigma: Estado

@dataclass
class Resultado:

    saida: Optional[int]
    estado: Estado
    passos: int
    terminou: bool

# -snap para snapshot
@dataclass
class EventoPasso: 
    numero: int
    passos: int
    instrucao: object
    i: int
    proximo: int
    sigma: Estado

def estado_inicial(programa: Programa, entradas: List[int]) -> Estado:
    sigma = {v: 0 for v in programa.variaveis}
    for k, valor in enumerate(entradas, start=1):
        if valor < 0:
            raise ValueError("as entradas devem pertencer aos naturais")
        sigma["X%d" % k] = valor
    return sigma

def snapshot_inicial(programa: Programa, entradas: List[int]) -> Snapshot:
    return Snapshot(1, estado_inicial(programa, entradas))

def eh_terminal(programa: Programa, s: Snapshot) -> bool:
    return s.i == programa.tamanho + 1

def passo(programa: Programa, i: int, sigma: Estado) -> int:
    ins = programa.instrucoes[i - 1]
    tipo = ins.tipo
    # caso 1: V <- V + 1
    if tipo == INC:
        sigma[ins.var] += 1
        return i + 1
    # caso 2: V <- V - 1
    if tipo == DEC:
        if sigma[ins.var] != 0:
            sigma[ins.var] -= 1
        return i + 1
    # caso 3: V <- V
    if tipo == NOP:
        return i + 1
    # caso 4: IF V != 0 GOTO L
    # 4.1: segue para a próxima
    if sigma[ins.var] == 0:
        return i + 1
    # 4.2: menor j rotulado L (ou n + 1)
    return ins.alvo

def sucessor(programa: Programa, s: Snapshot) -> Snapshot:
    if eh_terminal(programa, s):
        raise ValueError("um snapshot terminal não tem sucessor")
    tau = dict(s.sigma)
    j = passo(programa, s.i, tau)
    return Snapshot(j, tau)

def computacao(programa: Programa, entradas: List[int],
               limite: Optional[int] = None) -> Iterator[Snapshot]:
    s = snapshot_inicial(programa, entradas)
    yield s
    n = 0
    while not eh_terminal(programa, s):
        if limite is not None and n >= limite:
            return
        s = sucessor(programa, s)
        n += 1
        yield s

def _fecha_linha(programa: Programa, ins, proximo: int) -> bool:
    if programa.tamanho_grupo[ins.linha] == 1:
        return True
    if proximo == programa.tamanho + 1:
        return True
    return programa.instrucoes[proximo - 1].linha != ins.linha

def executar(programa: Programa, entradas: List[int], limite: int = LIMITE_PADRAO,
             observador: Optional[Callable[[EventoPasso], None]] = None,
             por_linha: bool = False) -> Resultado:
        
    sigma = estado_inicial(programa, entradas)
    instrucoes = programa.instrucoes
    fim = len(instrucoes) + 1
    i = 1
    passos = 0
    eventos = 0

    while i != fim:
        if passos >= limite:
            return Resultado(None, sigma, passos, False)
        ins = instrucoes[i - 1]
        j = passo(programa, i, sigma)
        passos += 1
        if observador is not None and (not por_linha or _fecha_linha(programa, ins, j)):
            eventos += 1
            observador(EventoPasso(eventos, passos, ins, i, j, sigma))
        i = j

    return Resultado(sigma["Y"], sigma, passos, True)

def calcular(programa: Programa, entradas: List[int],
             limite: int = LIMITE_PADRAO) -> Optional[int]:
    return executar(programa, entradas, limite).saida
