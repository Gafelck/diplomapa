# Diplomapa

**Quantas pessoas se formam em cada curso de graduação no Brasil?** Um painel em Power BI e um site respondem, por curso, estado, município e ano, de {PERIODO}.

### [Abrir o site]({SITE})

![Página inicial do painel](painel_power_bi/imagens/01_inicio.jpg)

## O problema

A resposta é pública, mas está espalhada em arquivos brutos do INEP, grandes e difíceis de comparar. O formato deles também muda de um ano para outro. O Diplomapa reúne {ANOS} edições do Censo da Educação Superior em um só lugar.

## Principais achados

- **O ensino a distância mudou o cenário:** passou de {EAD_INICIO} dos formados em {PRIMEIRO} para {EAD_FIM} em {ULTIMO}.
- **O número de formados cresceu {CRESCIMENTO}:** de {TOTAL_INICIO} para {TOTAL_FIM} por ano.
- **A região {REGIAO_MAIS} foi a que mais cresceu:** {REGIAO_MAIS_PCT} no período, contra {REGIAO_MENOS_PCT} na região {REGIAO_MENOS}.
- **A rede privada forma {PRIVADA} em cada 10 pessoas.**
- **As mulheres são {MULHERES} dos formados** (dados de {ANO_PERFIL}).

## Como foi feito

1. **Leitura e tratamento, em Power Query:** as consultas reúnem os arquivos de {ANOS} anos, padronizam nomes e códigos e tratam o formato novo de 2025.
2. **Modelo, no Power BI:** duas tabelas de fatos e nove dimensões, com 17 relacionamentos.
3. **Medidas, em DAX:** 36 medidas de totais, participação, variação anual, crescimento e rankings.
4. **Conferência:** o total de cada ano foi comparado com o arquivo original do INEP.
5. **Site, em Python:** um programa lê o arquivo do Power BI e gera {PAGINAS} páginas prontas, com {CURSOS_COM_PAGINA} cursos e os 27 estados.

## O painel

| Página | O que responde |
|---|---|
| Início | Qual é o panorama geral? |
| Cursos | Quais cursos mais formam e quais mais crescem? |
| Geografia | Onde as pessoas se formam? |
| Instituições | Quem forma mais, e em quais cursos? |
| Evolução histórica | O que mudou de {PERIODO}? |
| Explorar dados | Consulta livre, com nove filtros |
| Perfil | Quem se forma: gênero, idade e cor/raça |
| Sobre o projeto | Fonte, critérios e limites dos dados |

![Página Geografia, com mapa do Brasil por estado](painel_power_bi/imagens/03_geografia.jpg)

![Página Evolução histórica](painel_power_bi/imagens/05_evolucao_historica.jpg)

![Página Perfil](painel_power_bi/imagens/07_perfil.jpg)

O arquivo `.pbix` está em [Releases]({GITHUB}/diplomapa/releases) e abre no Power BI Desktop, que é gratuito.

## O que há neste repositório

| Pasta ou arquivo | Conteúdo |
|---|---|
| [`painel_power_bi/medidas.dax`](painel_power_bi/medidas.dax) | As 36 medidas do painel |
| [`painel_power_bi/consultas_power_query.pq`](painel_power_bi/consultas_power_query.pq) | Leitura e tratamento dos dados |
| [`painel_power_bi/imagens`](painel_power_bi/imagens) | As 8 páginas do painel |
| [`diplomapa_gerador`](diplomapa_gerador) | Programa em Python que gera o site |
| `index.html`, `mapa.html`, `cursos`, `estados`, `dados` e `assets` | O site publicado |

Os microdados não estão aqui por causa do tamanho. Eles são públicos e podem ser baixados no portal do INEP.

## Limites dos dados

- Só entram cursos de graduação.
- O local é onde o curso é oferecido, não onde a pessoa mora.
- Gênero, idade e cor/raça vão até {ANO_PERFIL}. Em 2025, o INEP passou a ocultar grupos de até três pessoas.

## Autor

{AUTOR}, analista de dados. [GitHub]({GITHUB})

Projeto independente, sem vínculo com o INEP.
