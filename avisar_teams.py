"""Avisa um chat do Teams por um fluxo do Power Automate (webhook).

    python avisar_teams.py            só mostra o que seria enviado
    python avisar_teams.py --enviar   envia para o endereço em TEAMS_WEBHOOK

O endereço do fluxo funciona como senha: fica em variável de ambiente, fora do código.
"""

import json
import os
import sys
import urllib.error
import urllib.request

MENSAGEM = "Dados atualizados"


def corpo(mensagem):
    cartao = {"type": "AdaptiveCard", "version": "1.4",
              "body": [{"type": "TextBlock", "text": mensagem, "weight": "Bolder", "wrap": True}]}
    return {"type": "message",
            "attachments": [{"contentType": "application/vnd.microsoft.card.adaptive", "content": cartao}]}


def main(argumentos):
    dados = json.dumps(corpo(MENSAGEM), ensure_ascii=False).encode("utf-8")
    if "--enviar" not in argumentos:
        print("Simulação, nada enviado:", dados.decode("utf-8"))
        return 0
    url = os.environ.get("TEAMS_WEBHOOK", "")
    if not url.startswith("https://"):
        print("Defina a variável de ambiente TEAMS_WEBHOOK.")
        return 1
    pedido = urllib.request.Request(url, data=dados, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(pedido, timeout=60) as resposta:
            print(f"Aviso entregue (resposta {resposta.status})")
        return 0
    except (urllib.error.URLError, TimeoutError) as erro:
        # só o tipo do erro: a mensagem completa poderia expor o endereço
        print(f"Falha no aviso ({type(erro).__name__})")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
