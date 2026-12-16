"""CLI do ARA 110 JavaScript Essencial."""
import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import servir, PORTA_PADRAO

AJUDA = """ARA 110 · JavaScript Essencial — variáveis, funções e DOM.
Playground simulado e seguro (sem eval), 100% local.

Uso:
  ./bin/ara110 demo                            demonstração offline
  ./bin/ara110 demo --json                     a mesma demo em JSON
  ./bin/ara110 executar exemplo/playground.json  executa os passos do arquivo
  ./bin/ara110 grafico [arquivo.svg]           gráfico das lições (SVG)
  ./bin/ara110 serve [--porta 1100]            interface em http://127.0.0.1:1100/
  ./bin/ara110 --version                       versão
  ./bin/ara110 help                            esta ajuda
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "version", "-v"):
        print(f"ara110 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    try:
        if comando == "demo":
            if "--json" in resto:
                print(json.dumps({"ok": True, "demo": core.demo()},
                                 ensure_ascii=False, indent=2))
            else:
                sys.stdout.write(core.relatorio_demo())
        elif comando == "executar":
            p = argparse.ArgumentParser(prog="ara110 executar")
            p.add_argument("arquivo")
            a = p.parse_args(resto)
            dados = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
            passos = dados.get("passos") if isinstance(dados, dict) else dados
            resultado = core.executar_passos(passos)
            for t in resultado["trace"]:
                print(f"  {t['passo']}. {t['codigo']}")
                print(f"     {t['saida']}")
            print(f"Variáveis: {len(resultado['variaveis'])} · "
                  f"funções: {', '.join(resultado['funcoes']) or '—'} · "
                  f"DOM: {resultado['dom']}")
        elif comando == "grafico":
            p = argparse.ArgumentParser(prog="ara110 grafico")
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            destino = Path(a.arquivo)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando == "serve":
            p = argparse.ArgumentParser(prog="ara110 serve")
            p.add_argument("--porta", type=int, default=PORTA_PADRAO)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroJS, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
