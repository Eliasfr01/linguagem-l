from .interpretador import (Resultado, Snapshot, calcular, computacao, eh_terminal, executar, snapshot_inicial, sucessor)
from .macros import expandir
from .modelos import ErroDeSintaxe, Programa
from .parser import interpretar_arquivo, interpretar_texto


def carregar(codigo: str) -> Programa:
    return expandir(interpretar_texto(codigo))

__all__ = [
    "ErroDeSintaxe", "Programa", "Resultado", "Snapshot", "calcular",
    "carregar", "computacao", "eh_terminal", "executar", "expandir",
    "interpretar_arquivo", "interpretar_texto", "snapshot_inicial", "sucessor",
]
