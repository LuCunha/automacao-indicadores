"""Cria os arquivos de entrada da demonstração. Todos os dados são inventados.

    python gerar_fontes.py

Fontes fictícias: ERP Orion (notas), TMS Vega (entregas) e Portal Aurora (devoluções).
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

PASTA = Path(__file__).resolve().parent / "dados" / "entrada"
CLIENTES = ["Mercado Boa Praça", "Rede Ipê", "Atacado Horizonte", "Loja Cais # Centro", "Armazém Serra Azul"]
PARCEIRAS = ["ENTREGAS FALCAO LTDA.", "ROTA CLARA SERVICOS LTDA", "VIA AMPLA EXPRESSA S/A"]
REGIOES = ["Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"]


def gerar(pasta=PASTA, quantidade=600, semente=7):
    sorteio = random.Random(semente)
    pasta.mkdir(parents=True, exist_ok=True)
    notas, entregas, devolucoes = [], [], []
    for i in range(1, quantidade + 1):
        nota, pedido = f"{i:09d}", f"PD{5000 + i}"
        emissao = date(2026, 1, 5) + timedelta(days=sorteio.randrange(0, 300))
        prazo = emissao + timedelta(days=sorteio.randrange(2, 9))
        parceira = sorteio.choice(PARCEIRAS)
        valor = round(sorteio.uniform(400, 25000), 2)
        # o nome do cliente fica por último porque pode conter o delimitador
        notas.append([nota, pedido, emissao.isoformat(), f"{valor:.2f}", sorteio.choice(REGIOES),
                      sorteio.choice(CLIENTES)])
        if sorteio.random() < 0.9:  # o restante segue pendente
            entrega = prazo + timedelta(days=sorteio.choice([-2, -1, 0, 0, 0, 1, 3]))
            # o TMS repete a mesma empresa com o código da unidade no fim
            nome = f"{parceira} - (0000{sorteio.randrange(1, 4)})" if sorteio.random() < 0.6 else parceira
            entregas.append([nota, pedido.lower(), nome, prazo.isoformat(), entrega.isoformat()])
        if sorteio.random() < 0.04:
            devolucoes.append([nota, pedido, sorteio.choice(["Avaria", "Recusa", "Endereço incorreto"])])

    with open(pasta / "orion_notas.txt", "w", encoding="latin-1", newline="") as arquivo:
        arquivo.write("NOTA#PEDIDO#EMISSAO#VALOR#REGIAO#CLIENTE\n")
        arquivo.writelines("#".join(linha) + "\n" for linha in notas)
    for nome, cabecalho, linhas in (
        ("vega_entregas.csv", ["nota", "pedido", "parceira", "prazo", "entrega"], entregas),
        ("aurora_devolucoes.csv", ["nota", "pedido", "motivo"], devolucoes),
    ):
        with open(pasta / nome, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.writer(arquivo, delimiter=";")
            escritor.writerow(cabecalho)
            escritor.writerows(linhas)
    return len(notas), len(entregas), len(devolucoes)


if __name__ == "__main__":
    print("Notas, entregas e devoluções geradas:", gerar())
