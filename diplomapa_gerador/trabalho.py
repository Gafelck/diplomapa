"""Parte "Trabalho e salário" das páginas de curso.

Os números vêm do Novo Caged, já resumidos em trabalho/resumo_caged_12_meses.csv.
Quais cargos aparecem em cada curso está em trabalho/cursos_e_cargos.json."""
import json
from html import escape
from pathlib import Path

import pandas as pd

import config

PASTA = Path(__file__).resolve().parent / "trabalho"
MINIMO = 100  # contratações necessárias para mostrar o salário de um cargo
MEDIA_IBGE = 39.4  # % dos graduados ocupados em trabalhos que não exigem diploma, em 2022
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
AVISOS = {
    "professores": "Professores concursados da rede pública não entram nestes números. Muitos contratos são de poucas aulas por semana, então o salário pode parecer mais baixo do que o de um cargo em tempo integral.",
    "autonomos": "Nesta área, muita gente trabalha por conta própria ou como empresa. Esses ganhos não aparecem aqui.",
    "comissao": "Corretores costumam ganhar comissão por venda, que pode não estar incluída no salário informado.",
}


def _pct(v):
    return f"{v:.1f}".replace(".", ",").replace(",0", "") + "%"


class Trabalho:
    def __init__(self):
        self.ativo = (PASTA / "resumo_caged_12_meses.csv").exists()
        if not self.ativo:
            return
        t = pd.read_csv(PASTA / "resumo_caged_12_meses.csv", dtype={"cbo": str})
        meses = sorted(c[6:] for c in t.cbo[t.cbo.str.startswith("TOTAL_")])
        nome = lambda m: f"{MESES[int(m[4:]) - 1]} de {m[:4]}"
        self.periodo = f"{nome(meses[0])} a {nome(meses[-1])}"
        self.qtd_meses = len(meses)
        mapa = json.loads((PASTA / "cursos_e_cargos.json").read_text(encoding="utf-8"))
        self.cargos, self.cursos = mapa["cargos"], mapa["cursos"]
        usados = {c for v in self.cursos.values() for c in v["cargos"]}
        if usados - set(self.cargos):
            raise SystemExit(f"ERRO: cargos sem nome em cursos_e_cargos.json: {sorted(usados - set(self.cargos))}")
        self.linhas = {}
        for r in t[t.cbo.isin(usados) & (t.uf != "NI")].itertuples():
            salario = [round(r.salario_p25), round(r.salario_mediano), round(r.salario_p75)] if r.com_salario >= MINIMO else []
            self.linhas[r.cbo, r.uf] = [int(r.admissoes), int(r.desligamentos)] + salario
        self.usados = set()

    def tem(self, endereco):
        return self.ativo and endereco in self.cursos

    def secao(self, d, endereco, nome):
        """HTML da seção. O assets/trabalho.js troca os números quando a pessoa escolhe um estado."""
        curso = self.cursos[endereco]
        self.usados.add(endereco)
        cargos = curso["cargos"]
        siglas = ["BR"] + sorted(d.sigla[u] for u in d.estados)
        dados = {uf: {c: self.linhas[c, uf] for c in cargos if (c, uf) in self.linhas} for uf in siglas}
        opcoes = '<option value="BR" data-l="no Brasil">Brasil inteiro</option>' + "".join(f'<option value="{d.sigla[u]}" data-l="{config.PREPOSICAO[u]} {u}">{u}</option>' for u in sorted(d.estados))
        pacote = json.dumps({"n": {c: self.cargos[c] for c in cargos}, "d": dados, "m": self.qtd_meses}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        brasil = dados["BR"]
        numero = lambda n: f"{n:,}".replace(",", ".")
        # versão sem JavaScript, que também é a que o Google lê
        ordem = sorted((c for c in cargos if len(brasil.get(c, [])) > 2), key=lambda c: -brasil[c][0])
        tabela = "".join(f'<tr><td>{escape(self.cargos[c][0])}</td><td class="n">R$ {numero(brasil[c][3])}</td><td class="n">{numero(brasil[c][0])}</td></tr>' for c in ordem)
        a, s = sum(v[0] for v in brasil.values()), sum(v[1] for v in brasil.values())
        um = len(cargos) == 1
        nestes = "neste cargo" if um else "nestes cargos"
        if a >= s:
            leitura = [f"Em {self.qtd_meses} meses, foram criados <b>{numero(a - s)} empregos</b> com carteira {nestes} no Brasil. A área cresceu."]
        else:
            leitura = [f"Em {self.qtd_meses} meses, foram perdidos <b>{numero(s - a)} empregos</b> com carteira {nestes} no Brasil. Mesmo assim, houve {numero(a)} contratações."]
        if ordem:
            c = ordem[0]
            leitura.append(("" if um else "O cargo com mais contratações é ") + f"<b>{escape(self.cargos[c][0])}</b>: metade começou ganhando até <b>R$ {numero(brasil[c][3])}</b>, e a outra metade, mais do que isso.")
        leitura = "".join(f"<li>{x}</li>" for x in leitura)
        aviso = f'<p class="nota">{AVISOS[curso["aviso"]]}</p>' if "aviso" in curso else ""
        diploma = fonte = ""
        if "ibge" in curso:
            v, area = curso["ibge"]
            diploma = (f'<div class="dip"><b>{_pct(100 - v)}</b><p><strong>dos formados em {escape(area)} que trabalham estão em ocupações que exigem diploma.</strong> '
                       f'A média de todos os cursos é de {_pct(100 - MEDIA_IBGE)}. O dado é de 2022 e vale para o Brasil.</p></div>')
            fonte = (f'<li>Formação e ocupação: Síntese de Indicadores Sociais 2026, do IBGE, com dados do Censo de 2022. O IBGE publica a parte que está em ocupações '
                     f'que não exigem diploma ({_pct(v)} em {escape(area)} e {_pct(MEDIA_IBGE)} na média). Aqui aparece o complemento.</li>')
        return f'''<section class="cor" id="trabalho"><div class="w"><div class="tcab"><div><h2>Trabalho e salário em {escape(nome)}</h2><p>{"O cargo mais ligado ao curso" if um else "Cargos ligados ao curso"} e quanto se paga na contratação, com carteira assinada. Dados de {self.periodo}.</p></div><div class="so-js"><label for="t-uf">Estado</label><select id="t-uf">{opcoes}</select></div></div>
<dl class="tnum"><div><dt>Contratações</dt><dd id="t-a">{numero(a)}</dd><dd class="exp">Quantas vezes alguém foi contratado</dd></div><div><dt>Saídas</dt><dd id="t-d">{numero(s)}</dd><dd class="exp">Demissões e pedidos para sair</dd></div><div><dt id="t-r">{"Empregos criados" if a >= s else "Empregos perdidos"}</dt><dd id="t-s">{numero(abs(a - s))}</dd><dd class="exp">Diferença entre contratações e saídas</dd></div></dl>
<div class="saber"><h3>O que dá para saber com isso</h3><ul id="t-l">{leitura}</ul><p>Estes números mostram o que já aconteceu. Não são vagas abertas hoje.</p></div>
<h3 style="margin-top:40px">Quanto se ganha ao ser contratado</h3><div class="ler so-js"><div class="fx" aria-hidden="true"><i style="left:22%;width:48%"></i><u style="left:42%"></u></div><ul><li><i class="lb"></i><span><b>Barra colorida:</b> metade das pessoas foi contratada ganhando um valor dentro desta faixa.</span></li><li><i class="lt"></i><span><b>Traço:</b> o salário do meio. Metade ganha menos e metade ganha mais. É o valor que aparece à direita.</span></li></ul></div>
<div id="t-c"><table><thead><tr><th>Cargo</th><th class="n">Salário do meio</th><th class="n">Contratações</th></tr></thead><tbody>{tabela}</tbody></table></div><p class="sub" id="t-z"></p>{aviso}{diploma}
<details><summary>De onde vêm os números e o que eles não mostram</summary><ul class="texto"><li>Salários, contratações e saídas: Novo Caged, do Ministério do Trabalho e Emprego, já com as declarações atrasadas e as exclusões.</li><li>A mesma pessoa pode ser contratada mais de uma vez no período.</li><li>Só entram empregos com carteira assinada. Servidores concursados, autônomos e quem tem o próprio negócio ficam de fora.</li><li>Os números são do cargo, não do curso: a mesma vaga pode ser ocupada por quem se formou em outra área.</li><li>O salário é o da contratação, sem descontar impostos e sem correção pela inflação. Quem já está no cargo pode ganhar mais.</li><li>O salário só aparece em cargos com pelo menos {MINIMO} contratações no período. A jornada pode variar de um contrato para outro.</li>{fonte}</ul></details></div><script type="application/json" id="t-dados">{pacote}</script></section>'''
