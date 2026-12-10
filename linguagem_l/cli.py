import argparse
import sys
from typing import List, Optional

from .interpretador import LIMITE_PADRAO, estado_inicial, executar
from .macros import expandir
from .modelos import ErroDeSintaxe, chave_variavel, eh_interna
from .parser import interpretar_arquivo

def _inteiro_nao_negativo(texto: str) -> int:
    try:
        valor = int(texto)
    except ValueError:
        raise argparse.ArgumentTypeError("%r não é um inteiro" % texto)
    if valor < 0:
        raise argparse.ArgumentTypeError("%r é negativo" % texto)
    return valor

def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="main.py",
        description="Interpretador da Linguagem L.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-snap", dest="verbose", action="count", default=0)
    p.add_argument("--max-passos", type=int, default=LIMITE_PADRAO, metavar="N")
    p.add_argument("--expandir", action="store_true")
    p.add_argument("programa")
    p.add_argument("entradas", nargs="*", type=_inteiro_nao_negativo, metavar="Xi")
    return p


def _formatar_estado(sigma, nomes) -> str:
    return ", ".join("%s = %d" % (v, sigma[v]) for v in nomes)


def main(argv: Optional[List[str]] = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass

    args = construir_parser().parse_args(argv)

    try:
        programa = expandir(interpretar_arquivo(args.programa))
    except (OSError, ErroDeSintaxe) as erro:
        print("Erro: %s" % erro, file=sys.stderr)
        return 1

    if args.expandir:
        print("Programa expandido (tamanho %d):" % programa.tamanho)
        for k, ins in enumerate(programa.instrucoes, start=1):
            print("%4d  %s" % (k, ins.texto()))
        print()

    entradas = args.entradas
    nomes_todos = sorted(set(programa.variaveis) | {"X%d" % k for k in range(1, len(entradas) + 1)},
                         key=chave_variavel)
    nomes_visiveis = [v for v in nomes_todos if not eh_interna(v)]

    observador = None
    if args.verbose:
        nomes = nomes_visiveis
        print("Estado inicial: %s" % _formatar_estado(estado_inicial(programa, entradas), nomes))

        def observador(ev):
            print("%4d linha %-3d %-24s %s"
                  % (ev.numero, ev.instrucao.linha,
                     programa.linhas_fonte[ev.instrucao.linha],
                     _formatar_estado(ev.sigma, nomes)))

    resultado = executar(programa, entradas, args.max_passos, observador,
                         por_linha=True)
    
    print("Y = %d" % resultado.saida)
    return 0

