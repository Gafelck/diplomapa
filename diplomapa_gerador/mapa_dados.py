"""Dados do mapa interativo (mapa.html).

O navegador só baixa o que a pessoa abre: primeiro o resumo do Brasil, depois o estado escolhido.
Cada lista de números tem pares [chave, formados, chave, formados...], onde
chave = posição do ano x 6 + (3 se a rede é pública) + (0 presencial, 1 EaD, 2 semipresencial)."""
import json

import config
from dados import nome_curso, slug
from graficos import MODELO

COMBINACOES = 6


def _pares(tabela):
    pares = []
    for chave, valor in zip(tabela.CHAVE, tabela.CONCLUINTES):
        pares += [int(chave), int(valor)]
    return pares


def _agrupar(fatos, colunas):
    """{valor da coluna: pares}; com duas colunas, um dicionário dentro do outro."""
    soma = fatos.groupby(colunas + ["CHAVE"], as_index=False).CONCLUINTES.sum()
    resultado = {}
    for nomes, grupo in soma.groupby(colunas):
        nivel = resultado
        nomes = [n if isinstance(n, str) else int(n) for n in nomes]
        for n in nomes[:-1]:
            nivel = nivel.setdefault(n, {})
        nivel[nomes[-1]] = _pares(grupo)
    return resultado


class DadosMapa:
    def __init__(self, d):
        self.d = d
        f = d.fatos[["ANO", "NO_CINE_ROTULO", "NO_UF", "CO_MUNICIPIO", "REDE", "TP_MODALIDADE_ENSINO", "CONCLUINTES"]].copy()
        f = f.astype({c: "int64" for c in ("ANO", "CO_MUNICIPIO", "TP_MODALIDADE_ENSINO", "CONCLUINTES")})
        modalidades = set(f.TP_MODALIDADE_ENSINO.unique())
        if not modalidades <= {1, 2, 3}:
            raise SystemExit(f"ERRO: modalidade desconhecida nos dados: {modalidades - {1, 2, 3}}.")
        self.semipresencial = 3 in modalidades
        f["CHAVE"] = (f.ANO - d.primeiro) * COMBINACOES + (f.REDE == "Pública") * 3 + f.TP_MODALIDADE_ENSINO - 1
        # todos os cursos que já formaram alguém no período, em ordem alfabética
        rotulos = sorted(f.NO_CINE_ROTULO.unique(), key=lambda c: slug(nome_curso(c)))
        self.rotulos = rotulos
        self.chave_curso = {c: slug(nome_curso(c)) for c in rotulos}
        if len(set(self.chave_curso.values())) != len(rotulos):
            raise SystemExit("ERRO: dois cursos ficaram com o mesmo nome no mapa. Ajuste os nomes no config.py.")
        f["CURSO"] = f.NO_CINE_ROTULO.map({c: i for i, c in enumerate(rotulos)}).astype(int)
        f["SG"] = f.NO_UF.map(d.sigla).where(f.NO_UF.isin(d.estados), "EXT")
        self.fatos = f

    def escrever(self, saida):
        d, f = self.d, self.fatos
        for pasta in ("dados/brasil", "dados/estados", "dados/municipios", "dados/contornos"):
            (saida / pasta).mkdir(parents=True, exist_ok=True)

        def gravar(nome, conteudo):
            texto = json.dumps(conteudo, ensure_ascii=False, separators=(",", ":"))
            (saida / "dados" / f"{nome}.js").write_text(f'(window.DM=window.DM||{{}})["{nome}"]={texto};', encoding="utf-8", newline="\n")

        contornos = json.loads((MODELO / "municipios.json").read_text(encoding="utf-8"))
        codigo_uf = {d.sigla[u]: None for u in d.estados}
        por_uf = f[f.SG != "EXT"]
        for sg, cod in zip(por_uf.SG, por_uf.CO_MUNICIPIO // 100000):
            codigo_uf[sg] = str(cod)
            if all(codigo_uf.values()):
                break
        gravar("brasil/resumo", {
            "anos": d.anos, "semi": self.semipresencial,
            "ufs": {d.sigla[u]: {"n": u, "p": config.PREPOSICAO[u], "u": d.endereco_estado[u]} for u in d.estados},
            "cursos": [[nome_curso(c), self.chave_curso[c], int(c in d.endereco_curso)] for c in self.rotulos],
            "tot": _agrupar(f, ["SG"]), "cur": _agrupar(f, ["CURSO"])})

        # um curso no país: dez arquivos, para não baixar todos os cursos de uma vez
        por_curso = _agrupar(f, ["CURSO", "SG"])
        for i in range(10):
            gravar(f"brasil/cursos-{i}", {c: v for c, v in por_curso.items() if c % 10 == i})

        self.sem_contorno = []
        nomes = dict(zip(d.municipios.CO_MUNICIPIO.astype("int64"), d.municipios.NO_MUNICIPIO))
        for sg, cod in codigo_uf.items():
            e = f[f.SG == sg]
            municipios = _agrupar(e, ["CO_MUNICIPIO"])
            gravar(f"estados/{sg}", {"mun": {c: [nomes[c], v] for c, v in municipios.items()}, "cur": _agrupar(e, ["CURSO"])})
            gravar(f"municipios/{sg}", _agrupar(e, ["CURSO", "CO_MUNICIPIO"]))
            formas = contornos[cod]
            gravar(f"contornos/{sg}", formas)
            self.sem_contorno += [f"{nomes[c]} ({sg})" for c in municipios if str(c) not in formas]
        self._conferir(saida)

    def _conferir(self, saida):
        """Soma de novo o que foi gravado: o mapa tem que bater com o resto do site."""
        def ler(nome):
            return json.loads((saida / "dados" / f"{nome}.js").read_text(encoding="utf-8").split("=", 2)[2].rstrip(";"))

        def total(p):
            return sum(p[1::2])

        certo = int(self.fatos.CONCLUINTES.sum())
        r = ler("brasil/resumo")
        somas = {"estados": sum(map(total, r["tot"].values())), "cursos": sum(map(total, r["cur"].values())),
                 "cursos por estado": sum(total(v) for i in range(10) for c in ler(f"brasil/cursos-{i}").values() for v in c.values())}
        fora = total(r["tot"].get("EXT", []))
        a = b = c = fora
        for sg in r["ufs"]:
            e = ler(f"estados/{sg}")
            a += sum(total(v) for _, v in e["mun"].values())
            b += sum(map(total, e["cur"].values()))
            c += sum(total(v) for m in ler(f"municipios/{sg}").values() for v in m.values())
        somas.update({"municípios": a, "cursos dos estados": b, "cursos dos municípios": c})
        errados = {k: v for k, v in somas.items() if v != certo}
        if errados:
            raise SystemExit(f"ERRO: os dados do mapa não batem com o total {certo}: {errados}")
