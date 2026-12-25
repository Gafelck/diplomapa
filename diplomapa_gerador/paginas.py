"""Passo 3: escrever as páginas do site.
Nos textos, @/ quer dizer "a raiz do site"; vira ../ ou nada, conforme a pasta da página."""
import json
from html import escape

import config
from dados import nome_curso, slug
from trabalho import Trabalho
from graficos import ALTURA, AZUL, LARGURA, MODELO, TEAL, barras, linha, mapa, numero, pct, tabela_por_ano, variacao

INEP = "https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/censo-da-educacao-superior"
MENU = [("i", "index.html", "Início"), ("m", "mapa.html", "Mapa"), ("c", "cursos/index.html", "Cursos"), ("e", "estados/index.html", "Estados"), ("s", "sobre.html", "Sobre")]
CAMPO_BUSCA = ('<div class="busca"><label for="busca">Procure um curso ou estado</label><input id="busca" type="search" autocomplete="off" '
               'placeholder="Ex.: Enfermagem ou Pará"><ul id="achados" hidden></ul></div>')


# ---------- frases que dependem dos números ----------
def comparacao(diferenca):
    return "mais do que" if diferenca > 0 else "menos do que"


def crescimento(atual, anterior):
    return atual / anterior - 1 if anterior else 0


def frase_do_ano(d, serie):
    """', 5,7% mais do que em 2024' (ou nada, se não havia formados antes)."""
    if not serie[-2]:
        return ""
    v = crescimento(serie[-1], serie[-2])
    return f", {pct(abs(v))} {comparacao(v)} em {d.anterior}"


def frase_do_periodo(d, serie):
    inicio, fim, pico = serie[0], serie[-1], max(serie)
    ano_pico = d.anos[serie.index(pico)]
    if inicio < 50:  # curso novo: comparar com quase zero daria um percentual sem sentido
        return f"O maior número foi em {ano_pico}: {numero(pico)} formados."
    v = fim / inicio - 1
    if v > .02:
        mudou = f"cresceu {pct(v, 0)}"
    elif v < -.02:
        mudou = f"caiu {pct(-v, 0)}"
    else:
        mudou = "ficou praticamente igual"
    texto = f"Entre {d.primeiro} e {d.ultimo}, o número de formados {mudou}: de {numero(inicio)} para {numero(fim)} por ano."
    if ano_pico == d.ultimo:
        return texto + f" O maior número da série é o de {d.ultimo}."
    return texto + f" O pico foi em {ano_pico}, com {numero(pico)}."


def titulo_ead(parte):
    if parte >= .5:
        return "O ensino a distância já forma mais da metade"
    if parte >= .45:
        return "O ensino a distância já forma quase metade"
    return f"O ensino a distância forma {pct(parte, 0)} do total"


def frase_presencial(d, serie):
    pico = serie.index(max(serie))
    depois = serie[pico:]
    if len(depois) > 1 and all(a > b for a, b in zip(depois, depois[1:])):
        return f"O presencial atingiu o pico em {d.anos[pico]} e caiu desde então."
    return f"O maior número do presencial foi em {d.anos[pico]}."


# ---------- pedaços que se repetem ----------
def topo(esquerda, direita=""):
    return f'<div class="duas"><div class="pilha">{esquerda}</div>{direita}</div>'


def destaques(itens):
    return '<dl class="nums">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in itens) + "</dl>"


def caminho(itens):
    partes = [f'<a href="@/{u}">{escape(a)}</a>' if i < len(itens) - 1 else escape(a) for i, (a, u) in enumerate(itens)]
    return '<nav class="migalha" aria-label="Você está em">' + " › ".join(partes) + "</nav>"


def modalidades(d, tabela):
    return [("Presencial", AZUL, d.serie(tabela[tabela.TP_MODALIDADE_ENSINO == 1])),
            ("A distância (EaD)", TEAL, d.serie(tabela[tabela.TP_MODALIDADE_ENSINO == 2]))]


def redes(d, tabela):
    return [("Rede privada", TEAL, d.serie(tabela[tabela.REDE == "Privada"])), ("Rede pública", AZUL, d.serie(tabela[tabela.REDE == "Pública"]))]


def dois_graficos(d, tabela, lugar):
    """Histórico lado a lado: modalidade e rede, com uma tabela só para os dois."""
    modal, rede = modalidades(d, tabela), redes(d, tabela)
    return (f'<div class="g2" style="margin-top:24px"><div><h3>Presencial e a distância</h3>{linha(d.anos, modal, f"Formados {lugar} por ano, presencial e a distância, de {d.periodo}")}</div>'
            f'<div><h3>Rede pública e privada</h3>{linha(d.anos, rede, f"Formados {lugar} por ano, na rede pública e na privada, de {d.periodo}")}</div></div>'
            + tabela_por_ano(d.anos, [("Total", "", d.serie(tabela))] + modal + rede))


def atalhos(itens):
    """Menu da própria página. itens: lista de (id da seção, texto)."""
    return '<nav class="atalhos" aria-label="Nesta página"><div class="w">' + "".join(f'<a href="#{i}">{t}</a>' for i, t in itens) + "</div></nav>"


def no_mapa(d, uf=None, curso=None, municipio=None):
    """Endereço do mapa interativo já com os filtros escolhidos."""
    filtros = [("uf", d.sigla[uf] if uf else None), ("mun", municipio), ("curso", slug(nome_curso(curso)) if curso else None)]
    return "@/mapa.html#" + "&".join(f"{k}={v}" for k, v in filtros if v)


def link_curso(d, curso):
    return f"@/cursos/{d.endereco_curso[curso]}.html" if curso in d.endereco_curso else None


def link_estado(d, uf):
    return f"@/estados/{d.endereco_estado[uf]}.html"


def secao_perfil(d, tabela):
    """Gênero, idade e cor ou raça. Os códigos são os da Dim_Perfil."""
    soma = tabela.groupby("CO_PERFIL").CONCLUINTES.sum()
    q = lambda codigo: int(soma.get(codigo, 0))
    mulheres, homens = q(11), q(12)
    total = mulheres + homens
    if total < 30:  # grupo pequeno demais para falar em percentual
        return ""
    idades = [("Até 24 anos", q(21) + q(22), None), ("25 a 29 anos", q(23), None), ("30 a 39 anos", q(24) + q(25), None),
              ("40 a 49 anos", q(26), None), ("50 anos ou mais", q(27) + q(28), None)]
    cores = sorted([(d.categorias_perfil[k], q(k), None) for k in range(31, 36)], key=lambda x: -x[1])
    declararam, nao_informaram = sum(v for _, v, _ in cores), q(36)
    return f'''<section class="cor" id="perfil"><div class="w"><h2>Quem se forma</h2><p>Perfil dos {numero(total)} formados de {d.ano_perfil}, último ano em que o INEP divulgou esses dados sem ocultar grupos pequenos.</p><div class="g3">
<div><h3>Mulheres e homens</h3>{barras([("Mulheres", mulheres, None), ("Homens", homens, None)], total)}</div><div><h3>Idade</h3>{barras(idades, sum(v for _, v, _ in idades))}</div>
<div><h3>Cor ou raça</h3>{barras(cores, declararam or 1)}<p class="sub" style="font-size:14px">Percentuais entre quem declarou. {pct(nao_informaram / (declararam + nao_informaram))} não informaram.</p></div></div></div></section>'''


class Site:
    def __init__(self, dados, saida):
        self.trabalho = Trabalho()
        self.d, self.saida = dados, saida
        self.urls = []
        for pasta in ("assets", "cursos", "estados"):
            (saida / pasta).mkdir(parents=True, exist_ok=True)

    def escrever(self, arquivo, texto):
        (self.saida / arquivo).write_text(texto, encoding="utf-8", newline="\n")

    # ---------- moldura comum: cabeçalho, menu, rodapé e o que o Google lê ----------
    def pagina(self, arquivo, titulo, descricao, corpo, menu="", migalha=None, conjunto=None, busca=False, no_google=True, codigo=""):
        d = self.d
        raiz = "../" if "/" in arquivo else ""
        url = config.SITE + ("" if arquivo == "index.html" else arquivo)
        if no_google:
            self.urls.append(url)
        fichas = []  # descrição do conteúdo num formato que os buscadores entendem (schema.org)
        if migalha:
            fichas.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": a, "item": config.SITE + b} for i, (a, b) in enumerate(migalha)]})
        if arquivo == "index.html":
            fichas.append({"@context": "https://schema.org", "@type": "WebSite", "name": "Diplomapa", "url": config.SITE, "inLanguage": "pt-BR", "description": descricao})
        if conjunto:
            fichas.append({"@context": "https://schema.org", "@type": "Dataset", "name": conjunto, "description": descricao, "url": url, "inLanguage": "pt-BR",
                           "temporalCoverage": f"{d.primeiro}/{d.ultimo}", "spatialCoverage": "Brasil",
                           "creator": {"@type": "Person", "name": config.AUTOR, "url": config.GITHUB}, "isBasedOn": INEP, "license": config.LICENCA})
        fichas = "".join('<script type="application/ld+json">' + json.dumps(f, ensure_ascii=False) + "</script>" for f in fichas)
        links = "".join(f'<a href="{raiz}{u}"{" aria-current=page" if k == menu else ""}>{r}</a>' for k, u, r in MENU)
        t, desc = escape(titulo), escape(descricao)
        fora = "" if no_google else '<meta name="robots" content="noindex">'
        codigo_busca = f'<script src="{raiz}assets/busca.js"></script>' if busca else ""
        self.escrever(arquivo, f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{desc}">{fora}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Diplomapa"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{t}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{config.SITE}assets/capa.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{raiz}assets/icone.svg" type="image/svg+xml"><meta name="theme-color" content="#0c2543">
<link rel="preload" href="{raiz}assets/inter.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{raiz}assets/estilo.css">
{fichas}</head><body>
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<header><div class="w"><a class="logo" href="{raiz}index.html"><img src="{raiz}assets/icone.svg" width="34" height="34" alt=""><span>Diplo<b>mapa</b></span></a><nav aria-label="Principal">{links}</nav></div></header>
<main id="conteudo">{corpo.replace("@/", raiz)}</main>
<footer><div class="w"><p>Fonte: microdados do Censo da Educação Superior, INEP, {d.periodo}. Só cursos de graduação.</p><p>Projeto independente de {config.AUTOR}, sem vínculo com o INEP. <a href="{config.GITHUB}">GitHub</a> · <a href="{raiz}sobre.html">Como os dados foram tratados</a></p></div></footer>
{codigo_busca}<script src="{raiz}assets/site.js"></script>{codigo.replace("@/", raiz)}</body></html>''')

    # ---------- página inicial ----------
    def inicio(self):
        d = self.d
        total, serie = d.total, d.total_por_ano
        modal = modalidades(d, d.fatos)
        presencial, ead = modal[0][2], modal[1][2]
        rede = d.somar(d.atual, "REDE")
        estados = d.ranking_estados
        lider = estados.index[0]
        cursos10 = [(nome_curso(c), v, link_curso(d, c)) for c, v in d.ranking_cursos.iloc[:10].items()]
        estados10 = [(u, v, link_estado(d, u)) for u, v in estados.iloc[:10].items()]
        corpo = f'''<div class="topo"><div class="w duas"><div class="pilha"><h1>Quantas pessoas se formam em cada curso no Brasil?</h1><div class="grande">{numero(total)}<small>pessoas concluíram uma graduação em {d.ultimo}{frase_do_ano(d, serie)}</small></div>{CAMPO_BUSCA}</div>
<div>{mapa(d, estados.to_dict(), destino=lambda u: no_mapa(d, u))}<p style="font-size:15px;margin-top:8px">Toque em um estado para dar zoom e ver os municípios.</p><a class="botao" href="@/mapa.html">Abrir o mapa com filtros</a></div></div></div>
{atalhos([("historico", "Histórico"), ("cursos", "Cursos"), ("estados", "Estados"), ("perfil", "Quem se forma"), ("dados", "Sobre os números")])}
<section id="historico"><div class="w"><h2>{titulo_ead(ead[-1] / total)}</h2><p>Em {d.primeiro}, {pct(ead[0] / serie[0], 0)} dos formados vinham de cursos EaD. Em {d.ultimo}, foram {pct(ead[-1] / total, 0)}. {frase_presencial(d, presencial)} A rede privada forma {round(rede["Privada"] / total * 10)} em cada 10 pessoas.</p>{dois_graficos(d, d.fatos, "no Brasil")}</div></section>
<section class="cor"><div class="w g2"><div id="cursos"><h2>Os cursos que mais formam</h2><p class="sub">Formados em {d.ultimo} e peso no total do país.</p>{barras(cursos10, total)}<p style="margin-top:20px"><a href="@/cursos/index.html">Ver todos os cursos</a></p></div>
<div id="estados"><h2>Os estados que mais formam</h2><p class="sub">{lider} concentra {pct(estados.iloc[0] / total, 0)} dos formados.</p>{barras(estados10, total)}<p style="margin-top:20px"><a href="@/estados/index.html">Ver os 27 estados</a></p></div></div></section>
''' + secao_perfil(d, d.perfil) + '''<section id="dados"><div class="w"><h2>Sobre os números</h2><div class="texto"><p>Os dados vêm dos microdados do Censo da Educação Superior, do INEP. Aqui eles aparecem prontos para consulta, sem precisar baixar nem tratar arquivos.</p><p><a href="@/sobre.html">Entenda como ler os números e quais são os limites deles</a></p></div></div></section>'''
        self.pagina("index.html", "Diplomapa: quantas pessoas se formam em cada curso no Brasil",
                    f"Em {d.ultimo}, {numero(total)} pessoas se formaram na graduação no Brasil. Veja os números por curso, estado e ano, de {d.periodo}, com dados do INEP.",
                    corpo, "i", conjunto=f"Formados na graduação no Brasil, {d.periodo}", busca=True)

    # ---------- uma página por curso ----------
    def curso(self, curso, areas):
        d = self.d
        nome, arquivo = nome_curso(curso), f"cursos/{d.endereco_curso[curso]}.html"
        todos = d.fatos[d.fatos.NO_CINE_ROTULO == curso]
        atual = todos[todos.ANO == d.ultimo]
        serie = d.serie(todos)
        total, modal = serie[-1], modalidades(d, todos)
        estados = d.somar(atual[atual.NO_UF.isin(d.estados)], "NO_UF")
        antes = d.somar(todos[todos.ANO == d.anterior], "NO_UF")
        publica = atual[atual.REDE == "Pública"].CONCLUINTES.sum()
        faculdades = [(d.nome_instituicao(c), v, None) for c, v in d.somar(atual, "CO_IES").iloc[:10].items()]
        migalha = [("Início", "index.html"), ("Cursos", "cursos/index.html"), (nome, arquivo)]
        aviso = config.NOMES.get(curso, ("", ""))[1]
        aviso = f'<p style="font-size:16px">{aviso}</p>' if aviso else ""
        numeros = destaques([("Posição entre os cursos", f"{d.posicao_curso[curso]}º"), ("Peso no total do país", pct(total / d.total)),
                             ("Formados a distância", pct(modal[1][2][-1] / total)), ("Na rede pública", pct(publica / total)),
                             ("Instituições que formaram", numero(atual.CO_IES.nunique()))])
        linhas = "".join(
            f'<tr><td><a href="{link_estado(d, u)}">{u}</a></td><td class="n">{numero(estados.get(u, 0))}</td><td class="n">{numero(antes.get(u, 0))}</td><td class="n op">{pct(estados.get(u, 0) / total)}</td></tr>'
            for u in sorted(d.estados, key=lambda u: -estados.get(u, 0)))
        vizinhos = [c for c in d.com_pagina if c != curso and areas[c] == areas[curso]][:12]
        outros = ""
        if vizinhos:
            itens = "".join(f'<li><a href="{link_curso(d, c)}">{escape(nome_curso(c))}</a></li>' for c in vizinhos)
            outros = f'<section><div class="w"><h2>Outros cursos da área</h2><p>{escape(areas[curso])}.</p><ul class="lista">{itens}</ul></div></section>'
        esquerda = (f'<h1>Quantas pessoas se formam em {escape(nome)}?</h1><div class="grande">{numero(total)}<small>formados no Brasil em {d.ultimo}{frase_do_ano(d, serie)}</small></div>{aviso}{numeros}')
        desenho = (mapa(d, estados.to_dict(), rotulo="formados em " + nome, destino=lambda u: no_mapa(d, u, curso))
                   + f'<a class="botao" href="{no_mapa(d, curso=curso)}">Ver por município, ano e rede</a>')
        endereco = d.endereco_curso[curso]
        tem_trabalho = self.trabalho.tem(endereco)
        trabalho = self.trabalho.secao(d, endereco, nome) if tem_trabalho else ""
        secoes = [("trabalho", "Trabalho e salário")] if tem_trabalho else []
        secoes += [("historico", "Histórico"), ("estados", "Estados"), ("instituicoes", "Instituições")]
        perfil = secao_perfil(d, d.perfil[d.perfil.NO_CINE_ROTULO == curso])
        secoes += [("perfil", "Quem se forma")] if perfil else []
        corpo = f'''<div class="topo"><div class="w">{caminho(migalha)}{topo(esquerda, f"<div>{desenho}</div>")}</div></div>
{atalhos(secoes)}
{trabalho}<section id="historico"><div class="w"><h2>Formados em {escape(nome)} por ano</h2><p>{frase_do_periodo(d, serie)}</p>{dois_graficos(d, todos, "em " + nome)}</div></section>
<section class="cor" id="estados"><div class="w"><h2>Formados em {escape(nome)} por estado</h2><p>{estados.index[0]} lidera, com {numero(estados.iloc[0])} formados, ou {pct(estados.iloc[0] / total)} do total do curso.</p><div class="rola" style="margin-top:18px"><table><thead><tr><th>Estado</th><th class="n">{d.ultimo}</th><th class="n">{d.anterior}</th><th class="n op">Peso no curso</th></tr></thead><tbody>{linhas}</tbody></table></div></div></section>
<section id="instituicoes"><div class="w"><h2>Instituições que mais formam em {escape(nome)}</h2><p>As dez maiores em {d.ultimo}, somando todas as unidades e polos.</p>{barras(faculdades, total)}</div></section>
{perfil}
{outros}'''
        titulo = f"{nome}: formados, salário e mercado de trabalho | Diplomapa" if tem_trabalho else f"Formados em {nome} no Brasil: números de {d.periodo} | Diplomapa"
        extra = "cargos, salários, " if tem_trabalho else ""
        self.pagina(arquivo, titulo,
                    f"{numero(total)} pessoas se formaram em {nome} no Brasil em {d.ultimo}. Veja {extra}a evolução desde {d.primeiro}, os números por estado e as instituições que mais formam.",
                    corpo, "c", migalha, f"Formados em {nome} no Brasil, {d.periodo}", codigo='<script src="@/assets/trabalho.js"></script>' if tem_trabalho else "")

    def lista_de_cursos(self):
        d = self.d
        ranking = d.ranking_cursos
        a, b, c = [nome_curso(x) for x in ranking.index[:3]]
        qtd = len(d.com_pagina)
        parte = pct(ranking[d.com_pagina].sum() / d.total, 0)
        so_maiores = d.com_pagina == list(ranking.index[:qtd])
        frase = f"Os {qtd} maiores cursos têm página própria e somam {parte}" if so_maiores else f"Os {qtd} cursos com página própria somam {parte}"
        linhas = ""
        for i, (curso, v) in enumerate(ranking.items()):
            nome, link = escape(nome_curso(curso)), link_curso(d, curso)
            nome = f'<a href="{link or no_mapa(d, curso=curso)}">{nome}</a>'
            linhas += f'<tr><td>{i + 1}º</td><td>{nome}</td><td class="n">{numero(v)}</td><td class="n op">{pct(v / d.total, 2)}</td></tr>'
        migalha = [("Início", "index.html"), ("Cursos", "cursos/index.html")]
        self.pagina("cursos/index.html", "Todos os cursos de graduação e quantas pessoas formam | Diplomapa",
                    f"Ranking dos {len(ranking)} cursos de graduação do Brasil pelo número de formados em {d.ultimo}. {a}, {b} e {c} lideram.",
                    f'''<div class="topo"><div class="w pilha">{caminho(migalha)}<h1>Quantas pessoas cada curso forma</h1><p>{a} lidera, com {numero(ranking.iloc[0])} formados em {d.ultimo}. {frase} dos formados do país. Os outros abrem no mapa.</p>{CAMPO_BUSCA}</div></div><section><div class="w"><h2>Os {len(ranking)} cursos, do maior para o menor</h2><div class="rola" style="margin-top:18px"><table><thead><tr><th>Posição</th><th>Curso</th><th class="n">Formados em {d.ultimo}</th><th class="n op">Peso no total</th></tr></thead><tbody>{linhas}</tbody></table></div></div></section>''',
                    "c", migalha, busca=True)

    # ---------- uma página por estado ----------
    def estado(self, uf):
        d = self.d
        prep, arquivo = config.PREPOSICAO[uf], f"estados/{d.endereco_estado[uf]}.html"
        no_estado, do_estado = f"{prep} {uf}", {"no": "do", "na": "da", "em": "de"}[prep] + f" {uf}"
        eh_df = uf == "Distrito Federal"  # o INEP trata o DF como um município só
        todos = d.fatos[d.fatos.NO_UF == uf]
        atual = todos[todos.ANO == d.ultimo]
        serie = d.serie(todos)
        total, modal = serie[-1], modalidades(d, todos)
        cursos = [(nome_curso(c), v, link_curso(d, c)) for c, v in d.somar(atual, "NO_CINE_ROTULO").iloc[:15].items()]
        faculdades = [(d.nome_instituicao(c), v, None) for c, v in d.somar(atual, "CO_IES").iloc[:12 if eh_df else 10].items()]
        numeros = [("Posição entre os estados", f"{d.posicao_estado[uf]}º"), ("Peso no total do país", pct(total / d.total)),
                   ("Formados a distância", pct(modal[1][2][-1] / total)), ("Na rede pública", pct(atual[atual.REDE == "Pública"].CONCLUINTES.sum() / total))]
        if eh_df:
            ao_lado = f'<div id="instituicoes"><h2>Instituições que mais formam</h2><p class="sub">Formados em {d.ultimo}, somando unidades e polos no DF.</p>{barras(faculdades, total)}</div>'
            abaixo = ""
        else:
            numeros.append(("Formados na capital", pct(atual[atual.IN_CAPITAL.astype(int) == 1].CONCLUINTES.sum() / total)))
            nomes = dict(zip(atual.CO_MUNICIPIO, atual.MUNICIPIO_UF))
            cidades = [(nomes[c].rsplit(" - ", 1)[0], v, no_mapa(d, uf, municipio=int(c))) for c, v in d.somar(atual, "CO_MUNICIPIO").iloc[:10].items()]
            ao_lado = f'<div id="municipios"><h2>Onde as pessoas se formam</h2><p class="sub">Municípios {do_estado} com mais formados em {d.ultimo}.</p>{barras(cidades, total)}<p style="margin-top:20px"><a href="{no_mapa(d, uf)}">Ver todos os municípios no mapa</a></p></div>'
            abaixo = f'<section id="instituicoes"><div class="w"><h2>Instituições que mais formam {no_estado}</h2><p>As dez maiores em {d.ultimo}, contando só os formados no estado.</p>{barras(faculdades, total)}</div></section>'
        vizinhos = "".join(f'<li><a href="{link_estado(d, u)}">{u}</a>: {numero(v)}</li>' for u, v in d.ranking_estados.items() if d.regiao[u] == d.regiao[uf] and u != uf)
        migalha = [("Início", "index.html"), ("Estados", "estados/index.html"), (uf, arquivo)]
        esquerda = f'<h1>Quantas pessoas se formam {no_estado}?</h1><div class="grande">{numero(total)}<small>pessoas concluíram uma graduação {no_estado} em {d.ultimo}{frase_do_ano(d, serie)}</small></div>{destaques(numeros)}'
        botao = "Filtrar por curso, ano e rede" if eh_df else "Dar zoom e ver os municípios"
        desenho = mapa(d, d.ranking_estados.to_dict(), foco=uf, legenda=False) + f'<a class="botao" href="{no_mapa(d, uf)}">{botao}</a>'
        perfil = secao_perfil(d, d.perfil[d.perfil.NO_UF == uf])
        secoes = [("historico", "Histórico"), ("cursos", "Cursos")] + ([] if eh_df else [("municipios", "Municípios")]) + [("instituicoes", "Instituições")] + ([("perfil", "Quem se forma")] if perfil else [])
        brasil = pct(crescimento(d.total, d.total_por_ano[0]), 0)
        corpo = f'''<div class="topo"><div class="w">{caminho(migalha)}{topo(esquerda, f"<div>{desenho}</div>")}</div></div>
{atalhos(secoes)}
<section id="historico"><div class="w"><h2>Formados {no_estado} por ano</h2><p>{frase_do_periodo(d, serie)} No Brasil, o crescimento no período foi de {brasil}.</p>{dois_graficos(d, todos, no_estado)}</div></section>
<section class="cor"><div class="w g2"><div id="cursos"><h2>Cursos que mais formam {no_estado}</h2><p class="sub">Formados em {d.ultimo} e peso no total do estado.</p>{barras(cursos, total)}</div>{ao_lado}</div></section>
{abaixo}
{perfil}
<section><div class="w"><h2>Outros estados da região {d.regiao[uf]}</h2><ul class="lista">{vizinhos}</ul></div></section>'''
        self.pagina(arquivo, f"Formados no ensino superior {no_estado}: números de {d.periodo} | Diplomapa",
                    f"{numero(total)} pessoas se formaram na graduação {no_estado} em {d.ultimo}. Veja os cursos, as cidades e as instituições que mais formam e a evolução desde {d.primeiro}.",
                    corpo, "e", migalha, f"Formados na graduação {no_estado}, {d.periodo}")

    def lista_de_estados(self):
        d = self.d
        ranking = d.ranking_estados
        a, b, c = ranking.index[:3]
        inicio = d.somar(d.fatos[d.fatos.ANO == d.primeiro], "NO_UF")
        linhas = "".join(
            f'<tr><td><a href="{link_estado(d, u)}">{u}</a></td><td class="n">{numero(v)}</td><td class="n">{numero(inicio[u])}</td><td class="n">{variacao(v / inicio[u] - 1)}</td><td class="n op">{pct(v / d.total)}</td></tr>'
            for u, v in ranking.items())
        migalha = [("Início", "index.html"), ("Estados", "estados/index.html")]
        esquerda = f"<h1>Formados no ensino superior por estado</h1><p>{a}, {b} e {c} formam {pct(ranking.iloc[:3].sum() / d.total, 0)} das pessoas que concluem a graduação no Brasil.</p>{CAMPO_BUSCA}"
        self.pagina("estados/index.html", "Formados no ensino superior por estado | Diplomapa",
                    f"Quantas pessoas se formam na graduação em cada um dos 27 estados. {a}, {b} e {c} lideram em {d.ultimo}.",
                    f'''<div class="topo"><div class="w">{caminho(migalha)}{topo(esquerda, mapa(d, ranking.to_dict()))}</div></div><section><div class="w"><h2>Os 27 estados em {d.ultimo}</h2><div class="rola" style="margin-top:18px"><table><thead><tr><th>Estado</th><th class="n">{d.ultimo}</th><th class="n">{d.primeiro}</th><th class="n">Crescimento</th><th class="n op">Peso no país</th></tr></thead><tbody>{linhas}</tbody></table></div><p>A soma dos estados é um pouco menor que o total do país, porque {numero(d.total - ranking.sum())} formados estão no exterior ou sem local informado.</p></div></section>''',
                    "e", migalha, busca=True)

    # ---------- mapa interativo (os números são preenchidos pelo assets/mapa.js) ----------
    def mapa_interativo(self):
        d = self.d
        botoes = lambda chave, itens: '<div class="seg" role="group" aria-label="' + chave[1] + '">' + "".join(
            f'<button type="button" data-f="{chave[0]}" value="{v}" aria-pressed="{str(not v).lower()}">{t}</button>' for v, t in itens) + "</div>"
        corpo = f'''<div class="topo" id="painel"><div class="w"><div id="erro" role="alert" hidden>Não foi possível carregar os números. <button type="button" class="acao" id="tentar">Tentar de novo</button></div>
<div class="quadro"><div class="filtros"><div class="largo"><label for="f-curso">Curso</label><select id="f-curso"><option value="">Todos os cursos</option></select></div>
<div><label for="f-uf">Estado</label><select id="f-uf"><option value="">Brasil inteiro</option></select></div>
<div><label for="f-mun">Município</label><select id="f-mun" disabled><option value="">Escolha um estado</option></select></div>
<div class="largo"><label for="f-ano">Ano <output id="f-ano-num">{d.ultimo}</output></label><input id="f-ano" type="range" min="{d.primeiro}" max="{d.ultimo}" step="1" value="{d.ultimo}"></div>
<div class="largo"><span class="rot">Rede</span>{botoes(("rede", "Rede"), [("", "Todas"), ("pub", "Pública"), ("pri", "Privada")])}</div>
<div class="largo"><span class="rot">Modalidade</span>{botoes(("mod", "Modalidade"), [("", "Todas"), ("1", "Presencial"), ("2", "EaD"), ("3", "Semipres.")])}</div></div>
<div class="info pilha" aria-live="polite"><h1 id="titulo">Formados por estado e município</h1><div class="grande" id="valor">{numero(d.total)}</div><p id="contexto">pessoas formadas em {d.ultimo}.</p></div>
<div class="lado"><div id="mapa" style="--prop:{LARGURA + 62:.0f}/{ALTURA + 6:.0f}"><button type="button" class="acao" id="voltar" hidden>← Brasil</button>{mapa(d, d.ranking_estados.to_dict(), legenda=False)}<div id="mapa-dica" hidden></div></div><ul class="leg" id="legenda" aria-label="Posição no ranking"></ul><p id="ajuda" style="font-size:15px;margin-top:8px">Toque em um estado para dar zoom e ver os municípios.</p></div>
<div class="extra"><button type="button" class="acao" id="limpar" hidden>Limpar filtros</button><p id="pagina" hidden><a href="@/index.html"></a></p></div></div>
<noscript><p>Para usar os filtros, ative o JavaScript. Sem ele, veja os números <a href="@/estados/index.html">por estado</a> e <a href="@/cursos/index.html">por curso</a>.</p></noscript></div></div>
<section><div class="w g2"><div><h2 id="t-lugares">Estados que mais formam</h2><div id="lugares"></div></div><div><h2 id="t-cursos">Cursos que mais formam no Brasil</h2><div id="cursos"></div></div></div></section>
<section class="cor"><div class="w"><h2 id="t-hist">Histórico, de {d.periodo}</h2><div id="hist"></div></div></section>
<section><div class="w"><h2>Como ler o mapa</h2><ul class="texto"><li><b>Município</b> é onde o curso é oferecido, não onde a pessoa mora. No ensino a distância, vale o polo.</li><li>A cor mostra a posição no ranking, com os filtros escolhidos.</li><li>O endereço da página guarda os filtros. Copie o link para compartilhar.</li></ul></div></section>'''
        self.pagina("mapa.html", "Mapa dos formados por estado e município | Diplomapa",
                    f"Mapa interativo com o número de formados na graduação por estado, município, curso e ano, de {d.periodo}, na rede pública e na privada.",
                    corpo, "m", [("Início", "index.html"), ("Mapa", "mapa.html")], f"Formados na graduação por município, {d.periodo}", codigo='<script src="@/assets/mapa.js"></script>')

    # ---------- textos fixos ----------
    def sobre(self):
        d, t = self.d, self.trabalho
        limite_trabalho = ("<li>Os salários e as vagas são só de empregos com carteira assinada. Eles são do cargo, e não de quem fez o curso.</li>" if t.ativo
                           else "<li>O número de formados não mostra quantos trabalham na área.</li>")
        outras_fontes = ", do Ministério do Trabalho e Emprego e do IBGE" if t.ativo else ""
        fonte_trabalho = (f'<p>Salários, contratações e demissões vêm do <a href="https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/estatisticas-trabalho/novo-caged">Novo Caged</a>, do Ministério do Trabalho e Emprego, de {t.periodo}. '
                          'O dado sobre diploma e ocupação é da Síntese de Indicadores Sociais 2026, do IBGE.</p>') if t.ativo else ""
        self.pagina("sobre.html", "Sobre os dados e como ler os números | Diplomapa",
                    "De onde vêm os números do Diplomapa, como foram tratados e quais são os limites dos dados do Censo da Educação Superior do INEP.",
                    f'''<div class="topo"><div class="w pilha"><h1>De onde vêm os números e como ler</h1><p>Quantas pessoas se formam em cada curso no Brasil? A resposta existe, mas está espalhada em arquivos brutos do INEP, grandes e difíceis de comparar. O Diplomapa reúne {len(d.anos)} anos desses arquivos em páginas simples.</p></div></div>
<section><div class="w g2"><div><h2>Como ler</h2><ul class="texto"><li><b>Formado</b> é quem concluiu o curso naquele ano. O INEP usa o termo “concluinte”.</li><li><b>Nível:</b> só cursos de graduação (bacharelado, licenciatura e tecnólogo). Pós-graduação e cursos sequenciais ficam de fora.</li><li><b>Local:</b> é onde o curso é oferecido, não onde a pessoa mora. No ensino a distância, vale o polo.</li><li><b>Curso:</b> os nomes seguem a classificação Cine Brasil, que agrupa cursos parecidos. Quando o nome oficial é pouco conhecido, usamos o mais comum e avisamos na página.</li></ul></div>
<div><h2>Limites</h2><ul class="texto"><li>Gênero, idade e cor ou raça vão até {d.ano_perfil}. Em 2025, o INEP passou a ocultar grupos de até 3 pessoas nesses dados.</li><li>O contorno dos municípios vem do IBGE. Os criados há pouco tempo podem não aparecer no desenho, mas estão nas listas.</li><li>Uma pessoa que conclui dois cursos no mesmo ano conta duas vezes.</li><li>Uma queda em um ano pode refletir atrasos ou mudanças na coleta, e não só menos formados.</li>{limite_trabalho}</ul></div></div></section>
<section class="cor"><div class="w g2"><div><h2>Fonte e tratamento</h2><div class="texto"><p>Os dados são os <a href="{INEP}">microdados do Censo da Educação Superior</a>, do INEP, de {d.periodo}.</p><p>Os arquivos de cada ano têm formatos diferentes. Eles foram padronizados e unidos em um só modelo no Power BI, e o total de cada ano foi comparado com o arquivo original.</p>{fonte_trabalho}<p><b>Licença:</b> você pode usar as tabelas e os gráficos do Diplomapa, desde que cite a fonte. Eles seguem a licença <a href="{config.LICENCA}">{config.LICENCA_NOME}</a>. Os dados originais são do INEP{outras_fontes}.</p></div></div><div><h2>Quem fez</h2><div class="texto"><p>{config.AUTOR}, analista de dados. O projeto é independente e não tem vínculo com o INEP nem com outros órgãos do governo.</p><p><a href="{config.GITHUB}">{config.GITHUB.removeprefix("https://")}</a></p></div></div></div></section>''',
                    "s", [("Início", "index.html"), ("Sobre os dados", "sobre.html")])

    def nao_encontrada(self):
        self.pagina("404.html", "Página não encontrada | Diplomapa", "Página não encontrada.",
                    f'<div class="topo"><div class="w pilha"><h1>Esta página não existe</h1><p>O endereço pode ter mudado. <a href="{config.SITE}">Volte ao início</a> e procure o curso ou estado.</p></div></div>', no_google=False)
        # esta página pode abrir em qualquer pasta, então os links dela precisam do endereço completo
        texto = (self.saida / "404.html").read_text(encoding="utf-8")
        for atributo in ("href", "src"):
            for alvo in ("assets/", "index.html", "cursos/", "estados/", "mapa.html", "sobre.html"):
                texto = texto.replace(f'{atributo}="{alvo}', f'{atributo}="{config.SITE}{alvo}')
        self.escrever("404.html", texto)

    def enderecos_antigos(self):
        """Página curta que leva do endereço antigo para o novo."""
        for antigo, novo in config.MUDARAM.items():
            if novo not in self.d.endereco_curso.values() or antigo in self.d.endereco_curso.values():
                continue
            self.escrever(f"cursos/{antigo}.html", f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Esta página mudou de endereço | Diplomapa</title>
<meta http-equiv="refresh" content="0; url={novo}.html"><link rel="canonical" href="{config.SITE}cursos/{novo}.html"></head>
<body><p>Esta página mudou de endereço. <a href="{novo}.html">Abrir a página nova</a>.</p></body></html>''')

    # ---------- arquivos de apoio ----------
    def busca(self):
        d = self.d
        itens = [{"n": nome_curso(c), "o": config.SINONIMOS.get(c, "") + " " + c, "v": int(d.ranking_cursos[c]), "u": f"cursos/{d.endereco_curso[c]}.html"} for c in d.com_pagina]
        itens += [{"n": u, "o": d.sigla[u], "v": int(d.ranking_estados[u]), "u": f"estados/{d.endereco_estado[u]}.html"} for u in d.estados]
        self.escrever("assets/busca.js", '{const p=document.currentScript.src.replace(/assets\\/busca\\.js.*/,"");window.BUSCA=' + json.dumps(itens, ensure_ascii=False) + ".map(b=>({...b,u:p+b.u}))}")

    def mapa_do_site(self, hoje):
        itens = "".join(f"<url><loc>{u}</loc><lastmod>{hoje}</lastmod></url>\n" for u in self.urls)
        self.escrever("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{itens}</urlset>\n')
        self.escrever("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {config.SITE}sitemap.xml\n")
        self.escrever(".nojekyll", "")

    def leia_me(self):
        """Página de apresentação do repositório no GitHub. O texto fica em modelo/README_github.md."""
        d = self.d
        inicio, fim = d.total_por_ano[0], d.total
        ead = modalidades(d, d.fatos)[1][2]
        ano = lambda a: d.somar(d.fatos[d.fatos.ANO == a], "NO_REGIAO")
        regioes = (ano(d.ultimo) / ano(d.primeiro) - 1).drop("Exterior / não informado", errors="ignore").sort_values()
        privada = d.somar(d.atual, "REDE")["Privada"] / fim
        sexo = d.perfil.groupby("CO_PERFIL").CONCLUINTES.sum()
        valores = {
            "SITE": config.SITE, "AUTOR": config.AUTOR, "GITHUB": config.GITHUB, "PERIODO": d.periodo,
            "PRIMEIRO": d.primeiro, "ULTIMO": d.ultimo, "ANOS": len(d.anos), "ANO_PERFIL": d.ano_perfil,
            "CURSOS_COM_PAGINA": len(d.com_pagina), "CURSOS": len(d.ranking_cursos), "PAGINAS": len(self.urls),
            "TOTAL_INICIO": numero(inicio), "TOTAL_FIM": numero(fim), "CRESCIMENTO": pct(fim / inicio - 1),
            "EAD_INICIO": pct(ead[0] / inicio), "EAD_FIM": pct(ead[-1] / fim),
            "REGIAO_MAIS": regioes.index[-1], "REGIAO_MAIS_PCT": pct(regioes.iloc[-1], 0),
            "REGIAO_MENOS": regioes.index[0], "REGIAO_MENOS_PCT": pct(regioes.iloc[0], 0),
            "PRIVADA": round(privada * 10), "MULHERES": pct(sexo[11] / (sexo[11] + sexo[12])),
        }
        texto = (MODELO / "README_github.md").read_text(encoding="utf-8")
        for nome, valor in valores.items():
            texto = texto.replace("{" + nome + "}", str(valor))
        self.escrever("README.md", texto)

    def tudo(self, hoje):
        d = self.d
        self.inicio()
        self.mapa_interativo()
        areas = {c: d.area(c) for c in d.com_pagina}
        for c in d.com_pagina:
            self.curso(c, areas)
        self.lista_de_cursos()
        for u in d.estados:
            self.estado(u)
        self.lista_de_estados()
        self.sobre()
        self.nao_encontrada()
        self.enderecos_antigos()
        self.busca()
        self.mapa_do_site(hoje)
        self.leia_me()
