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
ENVIAR = PASTA / "enviar"
LOTE = 90  # o GitHub aceita até 100 arquivos por envio


def separar_envios():
    """Divide o site em pastas pequenas (1, 2, 3...) para arrastar uma de cada vez para o GitHub.
    As páginas vão por último: assim o site nunca aponta para algo que ainda não chegou."""
    if ENVIAR.exists():
        shutil.rmtree(ENVIAR)
    ordem = {"dados": 0, "assets": 1, "cursos": 2, "estados": 2}
    itens = [(a, a.relative_to(SAIDA)) for a in SAIDA.rglob("*") if a.is_file()]
    itens.sort(key=lambda x: (ordem.get(x[1].parts[0], 3), x[1].as_posix()))
    fora = {"site", "enviar", ".venv", "__pycache__"}
    programa = [(a, Path("diplomapa_gerador") / a.relative_to(PASTA)) for a in PASTA.rglob("*")
                if a.is_file() and not fora & set(a.relative_to(PASTA).parts)]
    itens = programa + itens
    for i, (origem, destino) in enumerate(itens):
        alvo = ENVIAR / str(i // LOTE + 1) / destino
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(origem, alvo)
    return (len(itens) - 1) // LOTE + 1


def conferir_links(pasta):
    """Procura links internos que não levam a lugar nenhum."""
    quebrados = []
    for pagina in pasta.rglob("*.html"):
        for link in re.findall(r'(?:href|src)="([^"#]+)(?:#[^"]*)?"', pagina.read_text(encoding="utf-8")):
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
    for nome in ("estilo.css", "site.js", "mapa.js", "trabalho.js", "icone.svg", "inter.woff2", "poppins-600.woff2", "poppins-700.woff2"):
        shutil.copy(MODELO / nome, SAIDA / "assets" / nome)
    capa(d, SAIDA / "assets" / "capa.png")
    for extra in (PASTA / "extras").iterdir():  # ex.: arquivo de verificação do Google
        shutil.copy(extra, SAIDA / extra.name)

    print("     Preparando os dados do mapa...", flush=True)
    from mapa_dados import DadosMapa
    dados_mapa = DadosMapa(d)
    dados_mapa.escrever(SAIDA)

    print("3/3  Conferindo...", flush=True)
    quebrados = conferir_links(SAIDA)
    if quebrados:
        raise SystemExit("ERRO: links quebrados:\n" + "\n".join(quebrados[:20]))
    d.salvar_lista_cursos()
    envios = separar_envios()

    print("\nPRONTO. Confira se os totais batem com o Power BI (filtro Graduação):\n")
    for ano, total in zip(d.anos, d.total_por_ano):
        print(f"   {ano}   {total:>12,}".replace(",", "."))
    print(f"\n{len(site.urls)} páginas na pasta: {SAIDA}")
    print("Mapa: a soma dos municípios, estados e cursos bate com o total.")
    if dados_mapa.sem_contorno:
        print("Municípios que ficam só nas listas, sem desenho no mapa:", ", ".join(dados_mapa.sem_contorno))
    print(f"Para publicar: arraste para o GitHub o conteúdo das pastas 1 a {envios}, que estão em {ENVIAR}")
    print("Cursos separados do grupo do INEP:")
    print("\n".join(d.resumo_separados()))
    t = site.trabalho
    if t.ativo:
        print(f"Trabalho e salário: {len(t.usados)} cursos, com dados de {t.periodo}.")
        if set(t.cursos) - t.usados:
            print("ATENÇÃO: cursos do arquivo cursos_e_cargos.json sem página no site:", ", ".join(sorted(set(t.cursos) - t.usados)))
    else:
        print("ATENÇÃO: não achei trabalho/resumo_caged_12_meses.csv. As páginas saíram sem a parte de trabalho e salário.")
    if d.cursos_novos:
        print("Cursos que ganharam página agora:", ", ".join(d.cursos_novos))
    if d.cursos_sem_dados:
        print("ATENÇÃO: estes cursos tinham página e ficaram sem formados neste ano:", ", ".join(d.cursos_sem_dados))


if __name__ == "__main__":
    main()
