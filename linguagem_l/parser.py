import re
from typing import List, Tuple

from .modelos import (ADD, ASSIGN, DEC, GOTO, IF, INC, NOP, ZERO, ErroDeSintaxe, Linha)

_VAR = r"(?:[XZ][1-9]\d*|[XZ]|Y)"
_ROT = r"(?:[A-E][1-9]\d*|[A-E])"

_RE_ROTULO = re.compile(r"^\[\s*(%s)\s*\]\s*" % _ROT)
_RE_IF = re.compile(r"^(?:IF|SE)\s+(%s)\s*(?:!=|<>)\s*0\s+GOTO\s+(%s)$" % (_VAR, _ROT))
_RE_GOTO = re.compile(r"^GOTO\s+(%s)$" % _ROT)
_RE_ATRIB = re.compile(r"^(%s)\s*<-\s*(.+)$" % _VAR)
_RE_MAIS_UM = re.compile(r"^(%s)\s*\+\s*1$" % _VAR)
_RE_MENOS_UM = re.compile(r"^(%s)\s*-\s*1$" % _VAR)
_RE_VAR = re.compile(r"^(%s)$" % _VAR)
_RE_SOMA = re.compile(r"^(%s)\s*\+\s*(%s)$" % (_VAR, _VAR))

_SIMBOLOS = (
    ("̸=", "!="),
    ("≠", "!="),
    ("←", "<-"),
    ("−", "-"),
    ("–", "-"),
)

def _normalizar(texto: str) -> str:
    for antigo, novo in _SIMBOLOS:
        texto = texto.replace(antigo, novo)
    return texto.upper()

def _var(nome: str) -> str:
    return nome + "1" if nome in ("X", "Z") else nome

def _rot(nome: str) -> str:
    return nome + "1" if len(nome) == 1 else nome

def _erro(numero: int, texto: str, motivo: str) -> ErroDeSintaxe:
    return ErroDeSintaxe("linha %d: %s: %r" % (numero, motivo, texto))

def _interpretar_instrucao(numero: int, texto: str, rotulos: Tuple[str, ...], corpo: str) -> Linha:
    m = _RE_IF.match(corpo)
    if m:
        return Linha(numero, texto, rotulos, IF, var=_var(m.group(1)),
                     destino=_rot(m.group(2)))
    m = _RE_GOTO.match(corpo)
    if m:
        return Linha(numero, texto, rotulos, GOTO, destino=_rot(m.group(1)))
    m = _RE_ATRIB.match(corpo)
    if not m:
        raise _erro(numero, texto, "comando desconhecido")
    v = _var(m.group(1))
    rhs = m.group(2).strip()
    if rhs == "0":
        return Linha(numero, texto, rotulos, ZERO, var=v)
    m = _RE_MAIS_UM.match(rhs)
    if m:
        if _var(m.group(1)) != v:
            raise _erro(numero, texto, "V <- V + 1 exige a mesma variável dos dois lados")
        return Linha(numero, texto, rotulos, INC, var=v)
    m = _RE_MENOS_UM.match(rhs)
    if m:
        if _var(m.group(1)) != v:
            raise _erro(numero, texto, "V <- V - 1 exige a mesma variável dos dois lados")
        return Linha(numero, texto, rotulos, DEC, var=v)
    m = _RE_VAR.match(rhs)
    if m:
        w = _var(m.group(1))
        if w == v:
            return Linha(numero, texto, rotulos, NOP, var=v)
        return Linha(numero, texto, rotulos, ASSIGN, var=v, fonte1=w)
    m = _RE_SOMA.match(rhs)
    if m:
        return Linha(numero, texto, rotulos, ADD, var=v,
                     fonte1=_var(m.group(1)), fonte2=_var(m.group(2)))
    raise _erro(numero, texto, "expressão não suportada à direita de '<-'")


def interpretar_texto(codigo: str) -> List[Linha]:
    linhas: List[Linha] = []
    pendentes: List[str] = []

    for numero, bruto in enumerate(codigo.splitlines(), start=1):
        texto = bruto.split("#", 1)[0].strip()
        corpo = _normalizar(texto)
        if not corpo:
            continue

        rotulos = list(pendentes)
        pendentes = []
        while True:
            m = _RE_ROTULO.match(corpo)
            if not m:
                break
            rotulos.append(_rot(m.group(1)))
            corpo = corpo[m.end():]
            texto = texto[m.end():]

        if not corpo:
            pendentes = rotulos
            continue

        linhas.append(_interpretar_instrucao(numero, texto, tuple(rotulos), corpo))

    return linhas


def interpretar_arquivo(caminho: str) -> List[Linha]:
    with open(caminho, encoding="utf-8-sig") as arquivo:
        return interpretar_texto(arquivo.read())
