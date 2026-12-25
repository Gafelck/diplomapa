"""Tudo o que você pode querer mudar no site fica neste arquivo."""

# Arquivo do Power BI que tem os dados (o r antes das aspas é necessário no Windows)
PBIX = r"D:\programacao\Dashboard_INEP\Dashboard\Dashboard_Concluintes_INEP.pbix"

# Endereço do site. Se comprar um domínio, troque aqui e gere de novo. Termina com barra.
SITE = "https://gafelck.github.io/diplomapa/"

AUTOR = "Gabriel Jackson"
GITHUB = "https://github.com/Gafelck"

# Licença da organização dos dados feita no Diplomapa (os dados originais são do INEP).
# CC BY 4.0: qualquer pessoa pode usar, desde que cite o Diplomapa.
LICENCA = "https://creativecommons.org/licenses/by/4.0/"
LICENCA_NOME = "Creative Commons Atribuição 4.0 (CC BY 4.0)"

# Quantos cursos ganham página própria (os que mais formam)
QTD_CURSOS = 100

# O INEP usa nomes oficiais pouco conhecidos para alguns cursos.
# Aqui dizemos qual nome aparece no site e o aviso que vai na página.
# "nome no INEP": ("nome no site", "aviso")
NOMES = {
    "Análise e desenvolvimento de sistemas": ("Análise e Desenvolvimento de Sistemas", "O INEP conta este curso no mesmo grupo de Sistemas de Informação. Aqui separamos pelo tipo de diploma: esta página mostra os tecnólogos do grupo."),
    "Sistemas de informação": ("Sistemas de Informação", "O INEP conta este curso no mesmo grupo de Análise e Desenvolvimento de Sistemas. Aqui separamos pelo tipo de diploma: esta página mostra os bacharelados do grupo."),
    "Gestão de pessoas": ("Recursos Humanos", "Na classificação oficial, o curso aparece como “Gestão de pessoas”."),
    "Contabilidade": ("Ciências Contábeis", "Na classificação oficial, o curso aparece como “Contabilidade”."),
    "Educação física": ("Educação Física (bacharelado)", "Os números da licenciatura ficam em outra página, porque o INEP separa os dois cursos."),
    "Educação física formação de professor": ("Educação Física (licenciatura)", "Os números do bacharelado ficam em outra página, porque o INEP separa os dois cursos."),
    "Gestão de negócios": ("Processos Gerenciais", "Na classificação oficial, o curso aparece como “Gestão de negócios” e inclui Gestão Empresarial."),
    "Biologia formação de professor": ("Ciências Biológicas (licenciatura)", "O bacharelado é contado à parte pelo INEP."),
    "Biologia": ("Ciências Biológicas (bacharelado)", "A licenciatura é contada à parte pelo INEP."),
    "Economia": ("Ciências Econômicas", "Na classificação oficial, o curso aparece como “Economia”."),
    "Letras português inglês formação de professor": ("Letras Português e Inglês (licenciatura)", ""),
}

# Cursos que o INEP junta em um grupo só e que separamos pelo tipo de diploma (3 = tecnólogo)
# "nome no INEP": {tipo de diploma: "nome novo"}. Os outros tipos continuam com o nome do INEP.
SEPARAR = {"Sistemas de informação": {3: "Análise e desenvolvimento de sistemas"}}

# Páginas que mudaram de endereço: quem abrir a antiga vai para a nova
MUDARAM = {"analise-e-desenvolvimento-de-sistemas-e-sistemas-de-informacao": "analise-e-desenvolvimento-de-sistemas"}

# Outras palavras que levam ao curso na busca do site
SINONIMOS = {
    "Análise e desenvolvimento de sistemas": "ads tads ti tecnologia da informação",
    "Sistemas de informação": "si bsi ti tecnologia da informação",
    "Gestão de pessoas": "rh gestão de recursos humanos",
    "Contabilidade": "contabilidade contador",
    "Economia": "economia",
    "Biologia": "biologia",
    "Biologia formação de professor": "biologia",
    "Gestão de negócios": "gestão empresarial gestão de negócios",
    "Direito": "advocacia",
    "Medicina veterinária": "veterinaria",
    "Gestão da tecnologia da informação": "ti",
}

# "no Pará", "na Bahia", "em São Paulo"
PREPOSICAO = {
    "Acre": "no", "Alagoas": "em", "Amapá": "no", "Amazonas": "no", "Bahia": "na", "Ceará": "no",
    "Distrito Federal": "no", "Espírito Santo": "no", "Goiás": "em", "Maranhão": "no", "Mato Grosso": "em",
    "Mato Grosso do Sul": "em", "Minas Gerais": "em", "Pará": "no", "Paraíba": "na", "Paraná": "no",
    "Pernambuco": "em", "Piauí": "no", "Rio de Janeiro": "no", "Rio Grande do Norte": "no",
    "Rio Grande do Sul": "no", "Rondônia": "em", "Roraima": "em", "Santa Catarina": "em", "São Paulo": "em",
    "Sergipe": "em", "Tocantins": "no",
}
