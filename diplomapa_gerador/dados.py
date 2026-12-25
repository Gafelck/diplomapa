"""Passo 1: ler as tabelas do Power BI e deixar os dados prontos para as páginas."""
import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

import config

PASTA = Path(__file__).parent
LISTA_CURSOS = PASTA / "cursos_com_pagina.json"
GRADUACAO = 1  # código do INEP para o nível "graduação"


def ler_pbix(caminho):
    """Lê do arquivo .pbix só as tabelas que o site usa."""
    from pbixray import PBIXRay
    modelo = PBIXRay(str(caminho))
    nomes = ["Fato_Concluintes", "Fato_Perfil", "Dim_Curso", "Dim_Municipio", "Dim_IES", "Dim_Categoria", "Dim_Perfil"]
    return {nome: modelo.get_table(nome) for nome in nomes}


# ---------- nomes ----------
def slug(texto):
    """'Ciências Contábeis' vira 'ciencias-contabeis', para usar no endereço da página."""
    sem_acento = unicodedata.normalize("NFD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento).strip("-")


def iniciais(texto):
    minusculas = ("de", "da", "do", "e", "em", "das", "dos")
    return " ".join(p if p in minusculas else p[:1].upper() + p[1:] for p in texto.split())


def nome_curso(curso):
    """Nome que aparece no site."""
    if curso in config.NOMES:
        return config.NOMES[curso][0]
    final = " formação de professor"
    if curso.endswith(final):
        return iniciais(curso[:-len(final)]) + " (licenciatura)"
    return iniciais(curso)


class Dados:
    """Guarda tudo o que as páginas precisam, já filtrado para graduação."""

    def __init__(self, tabelas):
        self.cursos = tabelas["Dim_Curso"]
        self.municipios = tabelas["Dim_Municipio"]
        self.instituicoes = tabelas["Dim_IES"].set_index("CO_IES")
        self.categorias_perfil = tabelas["Dim_Perfil"].set_index("CO_PERFIL").CATEGORIA

        self.fatos = self._montar_fatos(tabelas)
        self.perfil = self._montar_perfil(tabelas["Fato_Perfil"])

        # Os anos vêm dos dados: quando entrar um Censo novo, o site acompanha sozinho
        self.anos = list(range(int(self.fatos.ANO.min()), int(self.fatos.ANO.max()) + 1))
        self.primeiro, self.ultimo, self.anterior = self.anos[0], self.anos[-1], self.anos[-2]
        self.periodo = f"{self.primeiro} a {self.ultimo}"
        self.atual = self.fatos[self.fatos.ANO == self.ultimo]
        self.total_por_ano = self.serie(self.fatos)
        self.total = self.total_por_ano[-1]

        self.ranking_cursos = self.somar(self.atual, "NO_CINE_ROTULO")
        self.posicao_curso = {c: i + 1 for i, c in enumerate(self.ranking_cursos.index)}
        self.com_pagina = self._escolher_cursos()
        self.endereco_curso = {c: slug(nome_curso(c)) for c in self.com_pagina}

        self.estados = list(config.PREPOSICAO)
        self.sigla = dict(zip(self.municipios.NO_UF, self.municipios.SG_UF))
        self.regiao = dict(zip(self.municipios.NO_UF, self.municipios.NO_REGIAO))
        self.ranking_estados = self.somar(self.atual[self.atual.NO_UF.isin(self.estados)], "NO_UF")
        self.posicao_estado = {u: i + 1 for i, u in enumerate(self.ranking_estados.index)}
        self.endereco_estado = {u: slug(u) for u in self.estados}
        self._conferir()

    def _montar_fatos(self, tabelas):
        fatos = tabelas["Fato_Concluintes"]
        fatos = fatos[(fatos.CONCLUINTES > 0) & (fatos.TP_NIVEL_ACADEMICO == GRADUACAO)]
        antes = fatos.CONCLUINTES.sum()
        fatos = (fatos
                 .merge(self.cursos[["CO_CURSO", "NO_CINE_ROTULO", "NO_CINE_AREA_GERAL"]], how="left")
                 .merge(self.municipios[["CO_MUNICIPIO", "NO_UF", "NO_REGIAO", "MUNICIPIO_UF", "IN_CAPITAL"]], how="left")
                 .merge(tabelas["Dim_Categoria"][["TP_CATEGORIA_ADMINISTRATIVA", "REDE"]], how="left"))
        if fatos.CONCLUINTES.sum() != antes:
            raise SystemExit("ERRO: o total mudou ao juntar as tabelas. Há código repetido em alguma dimensão.")
        sem_par = fatos[["NO_CINE_ROTULO", "NO_UF", "REDE"]].isna().any(axis=1).sum()
        if sem_par:
            raise SystemExit(f"ERRO: {sem_par} linhas sem curso, estado ou rede. Confira as dimensões no Power BI.")
        return self._separar(fatos)

    @staticmethod
    def _separar(tabela):
        """Divide os grupos do INEP indicados em SEPARAR, no config.py. Só muda o nome do curso, nunca o total."""
        tabela = tabela.copy()
        grau = pd.to_numeric(tabela.TP_GRAU_ACADEMICO, errors="coerce").fillna(-1).astype(int)
        original = tabela.NO_CINE_ROTULO.copy()
        for grupo, tipos in config.SEPARAR.items():
            for tipo, novo in tipos.items():
                if (original == novo).any():
                    raise SystemExit(f"ERRO: já existe um curso chamado {novo} nos dados. Ajuste o SEPARAR no config.py.")
                tabela.loc[(original == grupo) & (grau == tipo), "NO_CINE_ROTULO"] = novo
        return tabela

    def resumo_separados(self):
        """Mostra o que ficou em cada lado, para conferir na janela do programa."""
        linhas = []
        for grupo, tipos in config.SEPARAR.items():
            for curso in [*tipos.values(), grupo]:
                t = self.atual[self.atual.NO_CINE_ROTULO == curso]
                linhas.append(f"   {nome_curso(curso)}: {t.CONCLUINTES.sum():,} formados em {self.ultimo}".replace(",", "."))
                if "NO_CURSO" in self.cursos:
                    nomes = t.merge(self.cursos[["CO_CURSO", "NO_CURSO"]]).groupby("NO_CURSO").CONCLUINTES.sum().sort_values(ascending=False).iloc[:4]
                    linhas += [f"      {v:>7,} ".replace(",", ".") + str(n) for n, v in nomes.items()]
        return linhas

    def _montar_perfil(self, perfil):
        perfil = perfil[perfil.TP_NIVEL_ACADEMICO == GRADUACAO]
        self.ano_perfil = int(perfil.ANO.max())
        perfil = perfil[perfil.ANO == self.ano_perfil].astype({"CO_MUNICIPIO": "int64"})
        return self._separar(perfil.merge(self.cursos[["CO_CURSO", "NO_CINE_ROTULO"]])
                                   .merge(self.municipios[["CO_MUNICIPIO", "NO_UF"]]))

    def _escolher_cursos(self):
        """Os maiores cursos do ano, mais os que já tinham página.
        Assim nenhum endereço que o Google já conhece deixa de existir."""
        maiores = list(self.ranking_cursos.index[:config.QTD_CURSOS])
        ja_tinham = json.loads(LISTA_CURSOS.read_text(encoding="utf-8")) if LISTA_CURSOS.exists() else []
        self.cursos_novos = [c for c in maiores if ja_tinham and c not in ja_tinham]
        self.cursos_sem_dados = [c for c in ja_tinham if c not in self.posicao_curso]
        todos = set(maiores) | {c for c in ja_tinham if c in self.posicao_curso}
        return sorted(todos, key=self.posicao_curso.get)

    def salvar_lista_cursos(self):
        LISTA_CURSOS.write_text(json.dumps(self.com_pagina, ensure_ascii=False, indent=1), encoding="utf-8")

    def _conferir(self):
        if len(set(self.endereco_curso.values())) != len(self.com_pagina):
            raise SystemExit("ERRO: dois cursos ficaram com o mesmo endereço. Ajuste os nomes no config.py.")
        if len(self.ranking_estados) != 27:
            raise SystemExit("ERRO: esperava 27 estados. Confira os nomes na Dim_Municipio.")
        vazios = [a for a, v in zip(self.anos, self.total_por_ano) if not v]
        if vazios:
            raise SystemExit(f"ERRO: não há dados para {vazios}.")

    # ---------- contas usadas nas páginas ----------
    @staticmethod
    def somar(tabela, coluna):
        """Formados por curso, estado, cidade... do maior para o menor (empate: ordem alfabética)."""
        return tabela.groupby(coluna).CONCLUINTES.sum().sort_values(ascending=False, kind="stable")

    def serie(self, tabela):
        """Formados em cada ano, na ordem dos anos."""
        por_ano = tabela.groupby("ANO").CONCLUINTES.sum()
        return [int(por_ano.get(ano, 0)) for ano in self.anos]

    def area(self, curso):
        return self.atual[self.atual.NO_CINE_ROTULO == curso].NO_CINE_AREA_GERAL.mode()[0]

    def nome_instituicao(self, codigo):
        nome = re.sub(r"\b(De|Da|Do|Das|Dos|E|Em|Para|No|Na|A)\b(?!\.)", lambda m: m[0].lower(), str(self.instituicoes.NO_IES[codigo]))
        nome = nome[:1].upper() + nome[1:]
        sigla = self.instituicoes.SG_IES[codigo]
        sigla = "" if pd.isna(sigla) else str(sigla).strip()
        return f"{nome} ({sigla})" if sigla and len(sigla) <= 12 and sigla.lower() != nome.lower() else nome
