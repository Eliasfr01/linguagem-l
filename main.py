#!/usr/bin/env python3
import os
import sys

from linguagem_l.cli import main

if __name__ == "__main__":
    try:
        codigo = main()
        sys.stdout.flush()
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        codigo = 0
    sys.exit(codigo)
