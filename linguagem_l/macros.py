from typing import List

from .modelos import (ADD, ASSIGN, DEC, GOTO, IF, INC, NOP, ZERO,
                      ErroDeSintaxe, Instrucao, Linha, Programa,
                      chave_variavel)

class _Emissor:
    def __init__(self) -> None:
        self.saida: List[Instrucao] = []
        self._pendentes: List[str] = []
        self._n_var = 0
        self._n_rot = 0
        self.linha_atual = 0
        self.texto_atual = ""

    def nova_var(self) -> str:
        self._n_var += 1
        return "Z#%d" % self._n_var

    def novo_rotulo(self) -> str:
        self._n_rot += 1
        return "#R%d" % self._n_rot

    def marcar(self, rotulo: str) -> None:
        self._pendentes.append(rotulo)

    def emitir(self, tipo: str, var: str, destino=None, rotulos=()) -> None:
        todos = tuple(self._pendentes) + tuple(rotulos)
        self._pendentes = []
        self.saida.append(Instrucao(tipo, var, todos, destino, self.linha_atual))

    # macros
    def ir_para(self, destino: str) -> None:
        z = self.nova_var()
        self.emitir(INC, z)
        self.emitir(IF, z, destino)

    def zerar(self, v: str) -> None:
        r = self.novo_rotulo()
        self.emitir(DEC, v, rotulos=(r,))
        self.emitir(IF, v, r)

    def atribuir(self, v: str, w: str) -> None:

        if v == w:
            self.emitir(NOP, v)
            return
        z = self.nova_var()
        a, b, c, d, e = (self.novo_rotulo() for _ in range(5))
        self.zerar(v)
        self.emitir(IF, w, b, rotulos=(a,))
        self.ir_para(c)
        self.emitir(DEC, w, rotulos=(b,))
        self.emitir(INC, v)
        self.emitir(INC, z)
        self.ir_para(a)
        self.emitir(IF, z, d, rotulos=(c,))
        self.ir_para(e)
        self.emitir(DEC, z, rotulos=(d,))
        self.emitir(INC, w)
        self.ir_para(c)
        self.marcar(e)

    def somar(self, v: str, v1: str, v2: str) -> None:
        
        if v == v2 and v != v1:
            raise ErroDeSintaxe(
                "linha %d: %r destrói o 2º operando antes de lê-lo; use uma "
                "variável auxiliar (ex.: Z <- %s + %s e depois %s <- Z) ou "
                "escreva '%s <- %s + %s'"
                % (self.linha_atual, self.texto_atual, v1, v2, v, v, v2, v1))
        t = self.nova_var()
        b, a, e = (self.novo_rotulo() for _ in range(3))
        self.atribuir(v, v1)
        self.atribuir(t, v2)
        self.emitir(IF, t, a, rotulos=(b,))
        self.ir_para(e)
        self.emitir(DEC, t, rotulos=(a,))
        self.emitir(INC, v)
        self.ir_para(b)
        self.marcar(e)


def expandir(linhas: List[Linha]) -> Programa:
    em = _Emissor()
    variaveis_fonte = set()
    textos = {}

    for linha in linhas:
        em.linha_atual = linha.numero
        em.texto_atual = linha.texto
        textos[linha.numero] = linha.texto
        for r in linha.rotulos:
            em.marcar(r)
        for v in (linha.var, linha.fonte1, linha.fonte2):
            if v:
                variaveis_fonte.add(v)

        t = linha.tipo
        if t in (INC, DEC, NOP):
            em.emitir(t, linha.var)
        elif t == IF:
            em.emitir(IF, linha.var, linha.destino)
        elif t == GOTO:
            em.ir_para(linha.destino)
        elif t == ZERO:
            em.zerar(linha.var)
        elif t == ASSIGN:
            em.atribuir(linha.var, linha.fonte1)
        elif t == ADD:
            em.somar(linha.var, linha.fonte1, linha.fonte2)
        else:
            raise ErroDeSintaxe("linha %d: tipo desconhecido %r" % (linha.numero, t))

    return Programa(em.saida, sorted(variaveis_fonte, key=chave_variavel), textos)
