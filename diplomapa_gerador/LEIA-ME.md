# Gerador do site Diplomapa

Programa em Python que lê o arquivo do Power BI e escreve todas as páginas do site.

## Gerar o site

1. Salve e feche o Power BI.
2. Dê dois cliques em **GERAR_SITE.bat**.
3. Confira os totais por ano que aparecem na tela. Eles precisam bater com o Power BI, com o filtro Graduação.
4. O site abre no navegador. Os arquivos ficam na pasta `site`.

## Trabalho e salário

Os números ficam em `trabalho/resumo_caged_12_meses.csv`. Para atualizar, rode o programa `BAIXAR_CAGED.bat` (pasta `caged_12_meses`), copie o arquivo novo para a pasta `trabalho` e gere o site de novo.

Os cargos de cada curso estão em `trabalho/cursos_e_cargos.json`. Os códigos são da Classificação Brasileira de Ocupações.

## Publicar

O GitHub aceita até 100 arquivos por envio. Por isso, o programa separa tudo em pastas numeradas dentro de `enviar`.

1. Abra `github.com/Gafelck/diplomapa/upload/main`. Confira se o endereço termina em `main`, sem nome de pasta depois.
2. Entre na pasta `1`, selecione tudo, arraste para a página e clique em **Commit changes**.
3. Repita com as outras pastas, na ordem.

Na primeira vez, ele instala o que precisa e demora alguns minutos. Depois, leva cerca de um minuto.

Se o seu `.pbix` mudar de lugar, corrija a linha `PBIX` no `config.py` ou arraste o arquivo para cima do `GERAR_SITE.bat`.

## Quando sair um Censo novo

1. Baixe os microdados no site do INEP.
2. Inclua o ano no Power BI. Veja se os nomes das colunas mudaram, como aconteceu em 2025.
3. Compare o total do ano novo com o número divulgado pelo INEP.
4. Gere o site e confira os totais.
5. Publique como explicado acima.

Os anos, textos, gráficos e o mapa se ajustam sozinhos. Um curso que entra na lista dos maiores ganha página, e quem já tinha continua com a sua, para não quebrar links que o Google conhece.

**Perfil (gênero, idade, cor ou raça):** o site usa o último ano que estiver na tabela `Fato_Perfil`. A partir de 2025 o INEP oculta grupos de até 3 pessoas. Se você incluir esses anos, os totais ficam incompletos e o texto da seção "Quem se forma", no `paginas.py`, precisa mudar.

## O que mudar e onde

| Quero mudar | Arquivo |
|---|---|
| Endereço do site, seu nome, quantos cursos têm página | `config.py` |
| Nome de um curso no site | `config.py`, em `NOMES` |
| Textos das páginas | `paginas.py` |
| Cores e aparência | `modelo/estilo.css` |
| Texto de apresentação do repositório | `modelo/README_github.md` |
| Cores do mapa | `graficos.py`, em `CORES_MAPA`, e `modelo/mapa.js`, em `CORES` |
| Lugar das siglas fora do mapa | `graficos.py`, em `SIGLAS_FORA` |

Não apague `cursos_com_pagina.json` nem a pasta `extras`, que guarda o arquivo de verificação do Google.

## Como o código funciona

| Arquivo | O que faz |
|---|---|
| `gerar_site.py` | Comanda tudo: lê, escreve, confere os links e mostra os totais |
| `dados.py` | Lê as tabelas do `.pbix`, filtra graduação, junta as dimensões e calcula os rankings |
| `graficos.py` | Desenha barras, linhas e o mapa em HTML e SVG |
| `mapa_dados.py` | Prepara os números por município e confere se a soma bate com o total |
| `modelo/mapa.js` | Faz o mapa funcionar no navegador: filtros, zoom, listas e histórico |
| `modelo/municipios.json` | Contorno dos municípios (malha do IBGE, simplificada) |
| `trabalho.py` | Monta a parte de trabalho e salário das páginas de curso |
| `paginas.py` | Monta cada página, com os textos e as informações para o Google |

Cinco decisões que valem explicar:

- **As páginas já saem prontas.** Os números ficam escritos no HTML, então o site abre rápido, não precisa de servidor e o Google consegue ler.
- **O mapa usa a posição no ranking, não o valor.** São Paulo forma muito mais que os outros. Pelo valor, o resto do mapa ficaria quase da mesma cor.
- **O mapa baixa só o necessário.** Os números por município ficam na pasta `dados`, um arquivo por estado, e só chegam ao celular quando alguém abre aquele estado.
- **O programa para quando algo não bate.** Se o total muda ao juntar as tabelas, se falta um estado ou se há link quebrado, ele avisa em vez de gerar um site errado.
- **Os endereços não mudam.** Trocar o endereço de uma página faria o site perder o que já conquistou no Google.

Requer Python 3.10 ou mais novo.
