"""Passo 2: desenhar números, gráficos e mapa em HTML e SVG (sem bibliotecas no navegador)."""
import json
import math
import re
from html import escape
from pathlib import Path

MODELO = Path(__file__).parent / "modelo"
AZUL, TEAL = "#2a62b4", "#0f9bb3"
CORES_MAPA = ["#2be3f5", "#1ba3c6", "#17698f", "#12425f"]
COR_SEM_DADOS = "#0e2c45"


# ---------- números em português ----------
def numero(x):
    return f"{int(x):,}".replace(",", ".")


def pct(x, casas=1):
    return f"{x * 100:.{casas}f}".replace(".", ",") + "%"


def variacao(x):
    return ("+" if x > 0 else "") + pct(x)


def curto(v):
    if v >= 1e6:
        return f"{v / 1e6:.1f}".replace(".", ",").replace(",0", "") + " mi"
    if v >= 1000:
        return f"{v / 1e3:.1f}".replace(".", ",").replace(",0", "") + " mil"
    return f"{v:g}".replace(".", ",")


# ---------- mapa ----------
def _mercator(p):
    lon, lat = p
    return (lon + 74.2) * 15.2, (5.6 * math.pi / 180 - math.log(math.tan(math.pi / 4 + lat * math.pi / 360))) * 15.2 * 180 / math.pi


def _ler_contornos():
    """Transforma o arquivo de fronteiras (TopoJSON) em desenhos, um por estado."""
    topo = json.loads((MODELO / "brasil_estados.json").read_text(encoding="utf-8"))
    (sx, sy), (tx, ty) = topo["transform"]["scale"], topo["transform"]["translate"]
    arcos = []
    for arco in topo["arcs"]:
        x = y = 0
        pontos = []
        for dx, dy in arco:
            x, y = x + dx, y + dy
            pontos.append((x * sx + tx, y * sy + ty))
        arcos.append(pontos)
    estados = {}
    for g in topo["objects"]["estados"]["geometries"]:
        poligonos = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        aneis = []
        for anel in (a for p in poligonos for a in p):
            pontos = []
            for i in anel:
                trecho = arcos[i] if i >= 0 else arcos[~i][::-1]
                pontos += trecho if not pontos else trecho[1:]
            pontos = [tuple(round(v, 1) for v in _mercator(p)) for p in pontos]
            if max(x for x, _ in pontos) <= 620:  # deixa de fora as ilhas distantes
                aneis.append(pontos)
        estados[g["properties"]["NO_UF"]] = aneis
    return estados


CONTORNOS = _ler_contornos()
DESENHOS = {uf: "".join("M" + "L".join(f"{x:g} {y:g}" for x, y in a) + "Z" for a in aneis) for uf, aneis in CONTORNOS.items()}
LARGURA = max(x for aneis in CONTORNOS.values() for a in aneis for x, _ in a)
ALTURA = max(y for aneis in CONTORNOS.values() for a in aneis for _, y in a)
VISTA = f"-3 -3 {LARGURA + 62:.0f} {ALTURA + 6:.0f}"  # sobra à direita para as siglas do Nordeste


def cor_da_posicao(p):
    return CORES_MAPA[0 if p <= 3 else 1 if p <= 8 else 2 if p <= 16 else 3]


# Estados pequenos: a sigla fica fora do desenho, ligada por uma linha. (x, y) da sigla no mapa
SIGLAS_FORA = {"Rio Grande do Norte": (638, 172), "Paraíba": (642, 194), "Pernambuco": (642, 216), "Alagoas": (630, 238),
               "Sergipe": (606, 260), "Espírito Santo": (560, 398), "Rio de Janeiro": (530, 446), "Distrito Federal": (384, 316)}


def _centro(aneis):
    """Ponto do estado mais longe das bordas, onde a sigla cabe melhor."""
    anel = max(aneis, key=len)
    xs, ys = [x for x, _ in anel], [y for _, y in anel]
    melhor = (-1, 0, 0)
    for i in range(1, 30):
        for j in range(1, 30):
            x, y = min(xs) + (max(xs) - min(xs)) * i / 30, min(ys) + (max(ys) - min(ys)) * j / 30
            dentro = False
            for (a, b), (c, e) in zip(anel, anel[1:] + anel[:1]):
                if (b > y) != (e > y) and x < (c - a) * (y - b) / (e - b) + a:
                    dentro = not dentro
            if dentro:
                # a sigla é mais larga que alta: distância na horizontal vale menos
                melhor = max(melhor, (min(((x - a) / 1.5) ** 2 + (y - b) ** 2 for a, b in anel), x, y))
    return round(melhor[1], 1), round(melhor[2], 1)


CENTROS = {uf: _centro(aneis) for uf, aneis in CONTORNOS.items()}


def siglas(d, claras):
    """claras: estados pintados com cor clara, que pedem letra escura."""
    linhas = textos = ""
    for u in d.estados:
        x, y = CENTROS[u]
        classe = "escura" if u in claras else ""
        if u in SIGLAS_FORA:
            a, b = SIGLAS_FORA[u]
            if u != "Distrito Federal":  # a sigla do DF já fica encostada
                linhas += f'<line x1="{x}" y1="{y}" x2="{a - 15 if a > x else a + 15}" y2="{b}"/>'
            x, y, classe = a, b, "externa"
        textos += f'<text x="{x}" y="{y}" data-uf="{d.sigla[u]}" class="{classe}">{d.sigla[u]}</text>'
    return f'<g class="siglas" aria-hidden="true">{linhas}{textos}</g>'


def mapa(d, valores, legenda=True, foco=None, rotulo="formados", destino=None):
    """Mapa clicável. A cor segue a posição no ranking, não o valor:
    senão São Paulo se destacaria e o resto ficaria quase igual.
    destino: função que diz para onde cada estado leva (padrão: a página do estado)."""
    destino = destino or (lambda u: f"@/estados/{d.endereco_estado[u]}.html")
    ordem = sorted(d.estados, key=lambda u: -valores.get(u, 0))
    posicao = {u: i + 1 for i, u in enumerate(ordem)}
    claras = set()
    s = f'<div class="mapa"><svg viewBox="{VISTA}" role="group" aria-label="Mapa do Brasil por estado"><g class="ufs">'
    for u in d.estados:
        v, p = valores.get(u, 0), posicao[u]
        cor = cor_da_posicao(p) if v else COR_SEM_DADOS
        if foco:
            cor = CORES_MAPA[0] if u == foco else CORES_MAPA[2]
        if cor in CORES_MAPA[:2]:
            claras.add(u)
        apagado = " class=fora" if foco and u != foco else ""
        s += (f'<a href="{destino(u)}" data-uf="{d.sigla[u]}" aria-label="{u}: {numero(v)} {rotulo}">'
              f'<path fill="{cor}"{apagado} d="{DESENHOS[u]}"><title>{u}: {numero(v)} {rotulo} ({p}º)</title></path></a>')
    s += "</g>" + siglas(d, claras) + "</svg>"
    if legenda:
        s += '<ul class="leg" aria-label="Posição do estado">'
        for i, (cor, texto) in enumerate(zip(CORES_MAPA, ("1º ao 3º lugar", "4º ao 8º", "9º ao 16º", "17º ao 27º"))):
            borda = ";border:1px solid #5d8099" if i == 3 else ""
            s += f'<li><i style="background:{cor}{borda}"></i>{texto}</li>'
        s += "</ul>"
    return s + "</div>"


# ---------- gráfico de linha ----------
def _topo_do_eixo(maximo):
    """Arredonda para cima: 358 mil vira 400 mil."""
    e = 10 ** math.floor(math.log10(max(maximo, 1)))
    return next(k * e for k in (1, 1.5, 2, 3, 4, 5, 6, 8, 10) if k * e >= maximo)


def linha(anos, series, descricao):
    """series: lista de (nome, cor, valores), um valor por ano."""
    topo = _topo_do_eixo(max(max(v) for _, _, v in series))
    passos = 3 if str(topo)[0] in "36" or str(topo)[:2] == "15" else 4
    if topo < 4:
        passos = int(topo) or 1
    fim = len(anos) - 1
    dados = json.dumps({"anos": anos, "series": [{"nome": n, "v": v} for n, _, v in series]}, ensure_ascii=False)
    s = ""
    if len(series) > 1:
        s += '<ul class="leg">' + "".join(f'<li><i style="background:{c}"></i>{n}</li>' for n, c, _ in series) + "</ul>"
    s += (f'<div class="linha" tabindex="0" role="img" aria-label="{escape(descricao)}" data-d="{escape(dados)}">'
          '<div class="area"><svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">')
    alturas = [100 - 100 * i / passos for i in range(passos + 1)]
    s += "".join(f'<line x1="0" x2="100" y1="{y:g}" y2="{y:g}"/>' for y in alturas)
    for _, cor, v in series:
        s += f'<path stroke="{cor}" d="M' + "L".join(f"{i * 100 / fim:g} {100 - x / topo * 100:.2f}" for i, x in enumerate(v)) + '"/>'
    s += "</svg>"
    s += "".join(f'<span class="y" style="top:{y:g}%">{curto(topo * i / passos)}</span>' for i, y in enumerate(alturas))
    marcados = sorted(range(anos[-1], anos[0] - 1, -4))  # um ano a cada quatro, terminando no último
    s += "".join(f'<span class="x" style="left:{(a - anos[0]) * 100 / fim:g}%">{a}</span>' for a in marcados)
    s += "".join(f'<span class="pt" style="left:100%;top:{100 - v[-1] / topo * 100:.2f}%;background:{c}"></span>' for _, c, v in series)
    return s + '<span class="guia"></span><div class="dica"></div></div></div>'


def tabela_por_ano(anos, series):
    cabecalho = "".join(f'<th class="n">{nome}</th>' for nome, _, _ in series)
    linhas = "".join(f"<tr><td>{a}</td>" + "".join(f'<td class="n">{numero(v[i])}</td>' for _, _, v in series) + "</tr>" for i, a in enumerate(anos))
    return ('<details><summary>Ver os números ano a ano</summary><div class="rola"><table><thead><tr><th>Ano</th>'
            f"{cabecalho}</tr></thead><tbody>{linhas}</tbody></table></div></details>")


# ---------- barras ----------
def barras(itens, total=None):
    """itens: lista de (nome, valor, link ou None)."""
    maior = max([v for _, v, _ in itens] or [1])
    s = '<ol class="barras">'
    for nome, v, link in itens:
        texto = f'<a href="{link}">{escape(nome)}</a>' if link else escape(nome)
        parte = f"<small>{pct(v / total)}</small>" if total else ""
        s += (f'<li><span>{texto}</span><span class="v">{numero(v)}{parte}</span>'
              f'<span class="t"><i style="width:{v / maior * 100:.1f}%"></i></span></li>')
    return s + "</ol>"


# ---------- imagem que aparece ao compartilhar o link ----------
def capa(d, destino):
    from PIL import Image, ImageDraw, ImageFont
    k = 2  # desenha no dobro do tamanho e reduz, para a borda ficar lisa
    img = Image.new("RGB", (1200 * k, 630 * k), "#0e2b4a")
    pincel = ImageDraw.Draw(img)
    fonte = lambda arquivo, tam: ImageFont.truetype(str(MODELO / arquivo), tam * k)
    for u, aneis in CONTORNOS.items():
        for a in aneis:
            pts = [((x * 0.84 + 650) * k, (y * 0.84 + 50) * k) for x, y in a]
            pincel.polygon(pts, fill=cor_da_posicao(d.posicao_estado[u]))
            pincel.line(pts + pts[:1], fill="#a9e6f0", width=k)
    for i, texto in enumerate(("Quantas pessoas", "se formam em", "cada curso", "no Brasil?")):
        pincel.text((60 * k, (105 + i * 60) * k), texto, font=fonte("capa-titulo.ttf", 50), fill="white")
    pincel.text((56 * k, 355 * k), numero(d.total), font=fonte("capa-titulo.ttf", 84), fill=CORES_MAPA[0])
    pincel.text((60 * k, 475 * k), f"formados na graduação em {d.ultimo}", font=fonte("capa-texto.ttf", 22), fill="#d5e6f1")
    pincel.text((60 * k, 545 * k), "Diplomapa", font=fonte("capa-titulo.ttf", 28), fill="white")
    img.resize((1200, 630), Image.LANCZOS).save(destino)
