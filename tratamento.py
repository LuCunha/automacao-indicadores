"""Cruza as três fontes e grava dados/saida/consolidado.csv."""

import csv
import os
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent / "dados"


def ler_arquivo_delimitado(caminho, delimitador="#", encoding="latin-1"):
    """Lê texto delimitado aceitando o delimitador dentro da última coluna."""
    linhas = Path(caminho).read_text(encoding=encoding).splitlines()
    colunas = linhas[0].split(delimitador)
    return [dict(zip(colunas, linha.split(delimitador, len(colunas) - 1))) for linha in linhas[1:] if linha]


def ler_csv(caminho):
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


def chave(nota, pedido):
    """Nota sem zeros à esquerda e tudo em maiúsculas, para as fontes baterem."""
    return f"{nota.lstrip('0')}-{pedido}".upper()


def normalizar_parceira(nome):
    """Junta as variações "EMPRESA - (unidade)" em um nome só."""
    nome = re.sub(r"\s*-\s*\([^)]*\)\s*$", "", nome).rstrip(".").replace(",", " ")
    return " ".join(nome.split())


def consolidar(notas, entregas, devolucoes):
    por_entrega = {chave(e["nota"], e["pedido"]): e for e in entregas}
    por_devolucao = {chave(d["nota"], d["pedido"]): d["motivo"] for d in devolucoes}
    linhas = []
    for nota in notas:
        k = chave(nota["NOTA"], nota["PEDIDO"])
        entrega = por_entrega.get(k)
        if k in por_devolucao:
            status = "Devolvido"
        elif not entrega:
            status = "Pendente"
        else:  # datas em AAAA-MM-DD comparam como texto
            status = "No prazo" if entrega["entrega"] <= entrega["prazo"] else "Atrasado"
        linhas.append({
            "chave": k, "emissao": nota["EMISSAO"], "regiao": nota["REGIAO"], "cliente": nota["CLIENTE"],
            "parceira": normalizar_parceira(entrega["parceira"]) if entrega else "",
            "valor": nota["VALOR"], "status": status, "motivo": por_devolucao.get(k, ""),
        })
    return linhas


def gravar_seguro(linhas, destino, minimo=0.8):
    """Grava em arquivo temporário e só troca se o resultado fizer sentido."""
    destino = Path(destino)
    if not linhas:
        raise ValueError("Nada para gravar; o arquivo anterior foi mantido.")
    if destino.exists():
        anteriores = len(ler_csv(destino))
        if len(linhas) < anteriores * minimo:
            raise ValueError(f"Só {len(linhas)} linhas contra {anteriores}; o arquivo anterior foi mantido.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_suffix(".tmp")
    with open(temporario, "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)
    os.replace(temporario, destino)


def executar(base=BASE):
    entrada = Path(base) / "entrada"
    linhas = consolidar(ler_arquivo_delimitado(entrada / "orion_notas.txt"),
                        ler_csv(entrada / "vega_entregas.csv"),
                        ler_csv(entrada / "aurora_devolucoes.csv"))
    gravar_seguro(linhas, Path(base) / "saida" / "consolidado.csv")
    return len(linhas)


if __name__ == "__main__":
    print(f"{executar()} notas consolidadas")
