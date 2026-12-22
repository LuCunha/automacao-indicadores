# Automação de indicadores (demonstração)

Ciclo diário de dados para o **Grupo Nimbora**, uma empresa fictícia. Todas as fontes, nomes e números são simulados. Projeto pessoal, desenvolvido com apoio de ferramentas de IA.

Inspirado em rotinas que desenvolvo no dia a dia, recriado do zero com empresa e dados fictícios. Nenhum dado ou acesso real foi utilizado.

## O que faz

1. Gera os arquivos de três fontes fictícias: ERP Orion, TMS Vega e Portal Aurora.
2. Cruza as fontes, padroniza chaves e nomes e classifica cada nota (no prazo, atrasado, pendente, devolvido).
3. Grava o consolidado sem sobrescrever o anterior quando o resultado vem vazio ou muito menor.
4. Monta o resumo diário em HTML.
5. Simula o aviso no Teams.

O ciclo roda um por vez e registra cada etapa em `logs/ciclo.log`; se uma falha, as seguintes não rodam.

## Como rodar

Só precisa de Python 3.8 ou mais novo, sem instalar pacotes.

```powershell
python ciclo.py
```

```powershell
python -m unittest teste_tratamento
```

O painel que acompanha este projeto está no repositório `nimbora-painel`.
