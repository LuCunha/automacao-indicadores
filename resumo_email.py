"""Monta o resumo diário em HTML (dados/saida/resumo.html). Não envia e-mail."""

import html
from collections import Counter
from datetime import date
from pathlib import Path

from tratamento import BASE, ler_csv


def indicadores(linhas):
    total = Counter(l["status"] for l in linhas)
    entregues = total["No prazo"] + total["Atrasado"]
    return {
        "Notas": len(linhas),
        "Pendentes": total["Pendente"],
        "Devolvidas": total["Devolvido"],
        "Entregas no prazo": f"{total['No prazo'] / entregues:.1%}".replace(".", ",") if entregues else "-",
    }


def montar(linhas, hoje=None):
    hoje = hoje or date.today()
    cartoes = "".join(
        f'<td style="padding:12px 18px;border:1px solid #d5dbea"><small>{nome}</small><br>'
        f'<b style="font-size:22px">{valor}</b></td>'
        for nome, valor in indicadores(linhas).items())
    pendentes = Counter(l["regiao"] for l in linhas if l["status"] == "Pendente")
    tabela = "".join(f"<tr><td>{html.escape(r)}</td><td align='right'>{q}</td></tr>"
                     for r, q in pendentes.most_common())
    return (f'<!doctype html><meta charset="utf-8"><body style="font-family:Segoe UI,Arial;color:#0b1f4d">'
            f"<h2>Grupo Nimbora: resumo de {hoje:%d/%m/%Y}</h2><table><tr>{cartoes}</tr></table>"
            f"<h3>Pendentes por região</h3><table cellpadding='4'>{tabela}</table>"
            f"<p><small>Empresa fictícia, dados inventados.</small></p></body>")


def executar(base=BASE):
    saida = Path(base) / "saida"
    (saida / "resumo.html").write_text(montar(ler_csv(saida / "consolidado.csv")), encoding="utf-8")


if __name__ == "__main__":
    executar()
    print("Resumo gravado em dados/saida/resumo.html")
