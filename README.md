# Diplomapa

**Um site com mapa interativo que mostra quantas pessoas se formam em cada curso de graduação no Brasil.** Toque em um estado, veja os municípios e filtre por curso, ano, rede pública ou privada e modalidade.

### [Abrir o mapa](https://gafelck.github.io/diplomapa/mapa.html) · [Abrir o site](https://gafelck.github.io/diplomapa/)

[![Mapa interativo com zoom no Pará, mostrando os formados por município](painel_power_bi/imagens/00_mapa_site.jpg)](https://gafelck.github.io/diplomapa/mapa.html)

## O que dá para ver no site

- **Mapa interativo:** formados por estado e município, com filtros de curso, ano, rede e modalidade.
- **Cursos:** quantas pessoas cada curso forma, em quais estados e em quais instituições.
- **Trabalho e salário:** em dezenas de cursos, os cargos ligados a ele, quanto se paga na contratação e o saldo de vagas, por estado.
- **Estados:** os cursos, municípios e instituições que mais formam.
- **Histórico:** a evolução ano a ano, de 2009 a 2025.

O link do mapa guarda os filtros. Exemplo: [formados em Direito no Pará](https://gafelck.github.io/diplomapa/mapa.html#uf=PA&curso=direito).

## Por que existe

O INEP publica esses números, mas em arquivos brutos, grandes e difíceis de comparar. O formato deles também muda de um ano para outro. O Diplomapa reúne 17 edições do Censo da Educação Superior em um só lugar: um painel em Power BI, que trata os dados, e o site, feito a partir dele.

## Principais achados

- **O ensino a distância mudou o cenário:** passou de 13,8% dos formados em 2009 para 46,8% em 2025.
- **O número de formados cresceu 39,9%:** de 959.197 para 1.342.102 por ano.
- **A região Norte foi a que mais cresceu:** 81% no período, contra 26% na região Sul.
- **A rede privada forma 8 em cada 10 pessoas.**
- **As mulheres são 59,5% dos formados** (dados de 2024).

## Como foi feito

1. **Leitura e tratamento, em Power Query:** as consultas reúnem os arquivos de 17 anos, padronizam nomes e códigos e tratam o formato novo de 2025.
2. **Modelo, no Power BI:** duas tabelas de fatos e nove dimensões, com 17 relacionamentos.
3. **Medidas, em DAX:** 36 medidas de totais, participação, variação anual, crescimento e rankings.
4. **Conferência:** o total de cada ano foi comparado com o arquivo original do INEP.
5. **Site, em Python:** um programa lê o arquivo do Power BI e gera 132 páginas prontas, com 100 cursos e os 27 estados.

## O painel em Power BI

![Página inicial do painel](painel_power_bi/imagens/01_inicio.jpg)

| Página | O que responde |
|---|---|
| Início | Qual é o panorama geral? |
| Cursos | Quais cursos mais formam e quais mais crescem? |
| Geografia | Onde as pessoas se formam? |
| Instituições | Quem forma mais, e em quais cursos? |
| Evolução histórica | O que mudou de 2009 a 2025? |
| Explorar dados | Consulta livre, com nove filtros |
| Perfil | Quem se forma: gênero, idade e cor/raça |
| Sobre o projeto | Fonte, critérios e limites dos dados |

![Página Geografia, com mapa do Brasil por estado](painel_power_bi/imagens/03_geografia.jpg)

![Página Evolução histórica](painel_power_bi/imagens/05_evolucao_historica.jpg)

![Página Perfil](painel_power_bi/imagens/07_perfil.jpg)

O arquivo `.pbix` está em [Releases](https://github.com/Gafelck/diplomapa/releases) e abre no Power BI Desktop, que é gratuito.

## O que há neste repositório

| Pasta ou arquivo | Conteúdo |
|---|---|
| [`painel_power_bi/medidas.dax`](painel_power_bi/medidas.dax) | As 36 medidas do painel |
| [`painel_power_bi/consultas_power_query.pq`](painel_power_bi/consultas_power_query.pq) | Leitura e tratamento dos dados |
| [`painel_power_bi/imagens`](painel_power_bi/imagens) | Imagens do mapa e das 8 páginas do painel |
| [`diplomapa_gerador`](diplomapa_gerador) | Programa em Python que gera o site |
| `index.html`, `mapa.html`, `cursos`, `estados`, `dados` e `assets` | O site publicado |

Os microdados não estão aqui por causa do tamanho. Eles são públicos e podem ser baixados no portal do INEP.

## Limites dos dados

- Só entram cursos de graduação.
- O local é onde o curso é oferecido, não onde a pessoa mora.
- Gênero, idade e cor/raça vão até 2024. Em 2025, o INEP passou a ocultar grupos de até três pessoas.

## Autor

Gabriel Jackson, analista de dados. [GitHub](https://github.com/Gafelck)

Projeto independente, sem vínculo com o INEP.
