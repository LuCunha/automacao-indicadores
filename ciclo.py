"""Roda o ciclo completo, um por vez, registrando cada etapa em logs/ciclo.log.

    python ciclo.py
"""

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

PASTA = Path(__file__).resolve().parent
LOGS = PASTA / "logs"
TRAVA = LOGS / "ciclo.trava"
ETAPAS = ["gerar_fontes.py", "tratamento.py", "resumo_email.py", "avisar_teams.py"]


def registrar(texto):
    linha = f"{datetime.now():%d/%m/%Y %H:%M:%S}  {texto}"
    print(linha, flush=True)
    with open(LOGS / "ciclo.log", "a", encoding="utf-8") as arquivo:
        arquivo.write(linha + "\n")


def main():
    LOGS.mkdir(exist_ok=True)
    try:
        os.close(os.open(TRAVA, os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        registrar(f"Outro ciclo está rodando (se não estiver, apague {TRAVA.name}).")
        return 3
    try:
        for etapa in ETAPAS:
            registrar(f"início {etapa}")
            codigo = subprocess.run([sys.executable, str(PASTA / etapa)], cwd=PASTA).returncode
            registrar(f"fim {etapa}, código {codigo}")
            if codigo:
                registrar("PAROU: as etapas seguintes não rodaram.")
                return codigo
        return 0
    finally:
        TRAVA.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
