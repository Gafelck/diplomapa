"""Gera o site Diplomapa a partir do arquivo do Power BI.

Uso:  python gerar_site.py  [caminho do .pbix]
O resultado fica na pasta "site", pronto para enviar ao GitHub.
"""
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import config
from dados import Dados, ler_pbix

PASTA = Path(__file__).parent
SAIDA = PASTA / "site"


def conferir_links(pasta):
    """Procura links internos que não levam a lugar nenhum."""
    quebrados = []
    for pagina in pasta.rglob("*.html"):
        for link in re.findall(r'(?:href|src)="([^"#]+)"', pagina.read_text(encoding="utf-8")):
            if not link.startswith("http") and not (pagina.parent / link).exists():
                quebrados.append(f"{pagina.name}: {link}")
    return quebrados


def main():
    caminho = Path((sys.argv[1] if len(sys.argv) > 1 else config.PBIX).strip('"'))
    if not caminho.exists():
        raise SystemExit(f"ERRO: não achei o arquivo do Power BI:\n{caminho}\nCorrija a linha PBIX no config.py ou arraste o .pbix para cima do GERAR_SITE.bat.")

    print(f"1/3  Lendo {caminho.name} (menos de um minuto)...", flush=True)
    d = Dados(ler_pbix(caminho))

    print("2/3  Escrevendo as páginas...", flush=True)
    from graficos import MODELO, capa
    from paginas import Site
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    site = Site(d, SAIDA)
    site.tudo(date.today().isoformat())
    for nome in ("estilo.css", "site.js", "icone.svg", "inter.woff2", "poppins-600.woff2", "poppins-700.woff2"):
        shutil.copy(MODELO / nome, SAIDA / "assets" / nome)
    capa(d, SAIDA / "assets" / "capa.png")
    for extra in (PASTA / "extras").iterdir():  # ex.: arquivo de verificação do Google
        shutil.copy(extra, SAIDA / extra.name)

    print("3/3  Conferindo...", flush=True)
    quebrados = conferir_links(SAIDA)
    if quebrados:
        raise SystemExit("ERRO: links quebrados:\n" + "\n".join(quebrados[:20]))
    d.salvar_lista_cursos()

    print("\nPRONTO. Confira se os totais batem com o Power BI (filtro Graduação):\n")
    for ano, total in zip(d.anos, d.total_por_ano):
        print(f"   {ano}   {total:>12,}".replace(",", "."))
    print(f"\n{len(site.urls)} páginas na pasta: {SAIDA}")
    if d.cursos_novos:
        print("Cursos que ganharam página agora:", ", ".join(d.cursos_novos))
    if d.cursos_sem_dados:
        print("ATENÇÃO: estes cursos tinham página e ficaram sem formados neste ano:", ", ".join(d.cursos_sem_dados))


if __name__ == "__main__":
    main()
