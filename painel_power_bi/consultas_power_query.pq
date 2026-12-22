// Diplomapa: consultas do Power Query (linguagem M)
// Troque o valor de PastaRaiz pela pasta onde estão os microdados do INEP.

// ============================================================
// PastaRaiz
// ============================================================
"C:\caminho\para\microdados_inep" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// ============================================================
// fnLerCsvInep
// ============================================================
// Lê qualquer CSV dos microdados do INEP sem alterar nenhum valor.
// caminho: caminho completo do arquivo
// codificacao: 65001 = UTF-8 (2025) | 28591 = Latin-1 (2024)
(caminho as text, codificacao as number) as table =>
let
    Fonte = Csv.Document(
        File.Contents(caminho),
        [Delimiter = ";", Encoding = codificacao, QuoteStyle = QuoteStyle.Csv]
    ),
    // A primeira linha do arquivo é o cabeçalho oficial
    ComCabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true])
in
    ComCabecalho

// ============================================================
// CTRL_Leitura_Aluno_2025
// ============================================================
let
    Arquivo = PastaRaiz & "\2025\microdados_censo_educacao_superior_2025\dados\ces2025_microdados_tabela_aluno.csv",
    Tabela = fnLerCsvInep(Arquivo, 65001),
    Resultado = #table(
        {"Arquivo", "Linhas", "Colunas", "PrimeiraColuna"},
        {{"aluno_2025", Table.RowCount(Tabela), Table.ColumnCount(Tabela), Table.ColumnNames(Tabela){0}}}
    )
in
    Resultado

// ============================================================
// stg_Concluintes_2025
// ============================================================
let
    Arquivo = PastaRaiz & "\2025\microdados_censo_educacao_superior_2025\dados\ces2025_microdados_tabela_aluno.csv",
    Fonte = fnLerCsvInep(Arquivo, 65001),

    // 1. Mantém só as colunas usadas (284 -> 10). Não muda o número de linhas.
    Colunas = Table.SelectColumns(Fonte, {
        "NU_ANO_CENSO", "TP_NIVEL_AGREGACAO", "CO_IES", "CO_CURSO", "CO_MUNICIPIO_LO",
        "TP_MODALIDADE_ENSINO", "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO",
        "TP_CATEGORIA_ADMINISTRATIVA", "QT_CONC"
    }),

    // 2. Nível 3 = curso x local de oferta (dicionário: TP_NIVEL_AGREGACAO).
    //    Os níveis 1 e 2 repetem o mesmo total; somar todos triplicaria os concluintes.
    //    975.145 -> 922.697 linhas.
    Nivel3 = Table.SelectRows(Colunas, each [TP_NIVEL_AGREGACAO] = "3"),
    SemNivel = Table.RemoveColumns(Nivel3, {"TP_NIVEL_AGREGACAO"}),

    // 3. Tipagem explícita. Campos vazios no CSV viram null.
    Tipado = Table.TransformColumnTypes(SemNivel, {
        {"NU_ANO_CENSO", Int64.Type}, {"CO_IES", Int64.Type}, {"CO_CURSO", Int64.Type},
        {"CO_MUNICIPIO_LO", Int64.Type}, {"TP_MODALIDADE_ENSINO", Int64.Type},
        {"TP_GRAU_ACADEMICO", Int64.Type}, {"TP_NIVEL_ACADEMICO", Int64.Type},
        {"TP_CATEGORIA_ADMINISTRATIVA", Int64.Type}, {"QT_CONC", Int64.Type}
    }),

    // 4. Soma os polos de um mesmo curso no mesmo município.
    //    Curso, IES, modalidade, grau, nível e categoria são fixos por curso (auditado).
    //    922.697 -> 731.842 linhas; soma de concluintes não muda.
    Agrupado = Table.Group(Tipado,
        {"NU_ANO_CENSO", "CO_IES", "CO_CURSO", "CO_MUNICIPIO_LO", "TP_MODALIDADE_ENSINO",
         "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO", "TP_CATEGORIA_ADMINISTRATIVA"},
        {{"CONCLUINTES", each List.Sum([QT_CONC]), Int64.Type}}),

    // 5. Nomes padronizados do projeto
    Renomeado = Table.RenameColumns(Agrupado, {
        {"NU_ANO_CENSO", "ANO"}, {"CO_MUNICIPIO_LO", "CO_MUNICIPIO"}}),

    // 6. Nulos documentados (convenção do projeto, não é código do INEP):
    //    CO_MUNICIPIO nulo = local de oferta no exterior  -> -1 "Exterior / não informado"
    //    TP_GRAU_ACADEMICO nulo = Área Básica ou sequencial -> -1 "Não aplicável"
    SemNulos = Table.ReplaceValue(Renomeado, null, -1, Replacer.ReplaceValue,
        {"CO_MUNICIPIO", "TP_GRAU_ACADEMICO"})
in
    SemNulos

// ============================================================
// CTRL_Concluintes_2025
// ============================================================
let
    // Table.Buffer guarda a tabela na memória para o arquivo não ser lido 5 vezes
    T = Table.Buffer(stg_Concluintes_2025),
    Linhas = Table.RowCount(T),
    SemMunicipio = Table.SelectRows(T, each [CO_MUNICIPIO] = -1),
    ChavesDistintas = Table.RowCount(Table.Distinct(Table.SelectColumns(T, {"ANO", "CO_CURSO", "CO_MUNICIPIO"}))),
    Resultado = #table(
        {"Controle", "Obtido", "Esperado"},
        {
            {"Linhas", Linhas, 731842},
            {"Soma de concluintes", List.Sum(T[CONCLUINTES]), 1342223},
            {"Linhas sem município (-1)", Table.RowCount(SemMunicipio), 453},
            {"Concluintes sem município (-1)", List.Sum(SemMunicipio[CONCLUINTES]), 367},
            {"Chaves repetidas (ano + curso + município)", Linhas - ChavesDistintas, 0}
        }
    ),
    ComStatus = Table.AddColumn(Resultado, "OK", each [Obtido] = [Esperado], type logical)
in
    ComStatus

// ============================================================
// stg_Concluintes_2024
// ============================================================
let
    Arquivo = PastaRaiz & "\2024\microdados_censo_da_educacao_superior_2024\dados\MICRODADOS_CADASTRO_CURSOS_2024.CSV",
    // 2024 usa codificação Latin-1 (ISO-8859-1) = 28591
    Fonte = fnLerCsvInep(Arquivo, 28591),

    // 1. Mantém só as colunas usadas (223 -> 10). Não muda o número de linhas.
    Colunas = Table.SelectColumns(Fonte, {
        "NU_ANO_CENSO", "TP_DIMENSAO", "CO_IES", "CO_CURSO", "CO_MUNICIPIO",
        "TP_MODALIDADE_ENSINO", "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO",
        "TP_CATEGORIA_ADMINISTRATIVA", "QT_CONC"
    }),

    // 2. Remove TP_DIMENSAO = 3 (EaD só com total Brasil). Essas linhas existem
    //    para contar cursos, vagas e inscritos e têm 0 concluintes (auditado).
    //    720.349 -> 709.030 linhas; soma de concluintes não muda.
    SemDimensao3 = Table.SelectRows(Colunas, each [TP_DIMENSAO] <> "3"),
    SemDimensao = Table.RemoveColumns(SemDimensao3, {"TP_DIMENSAO"}),

    // 3. Tipagem explícita. Campos vazios no CSV viram null.
    Tipado = Table.TransformColumnTypes(SemDimensao, {
        {"NU_ANO_CENSO", Int64.Type}, {"CO_IES", Int64.Type}, {"CO_CURSO", Int64.Type},
        {"CO_MUNICIPIO", Int64.Type}, {"TP_MODALIDADE_ENSINO", Int64.Type},
        {"TP_GRAU_ACADEMICO", Int64.Type}, {"TP_NIVEL_ACADEMICO", Int64.Type},
        {"TP_CATEGORIA_ADMINISTRATIVA", Int64.Type}, {"QT_CONC", Int64.Type}
    }),

    // 4. Mesmo nível de 2025: ano x curso x município.
    //    Em 2024 já vem nesse nível: 709.030 -> 709.030 linhas.
    Agrupado = Table.Group(Tipado,
        {"NU_ANO_CENSO", "CO_IES", "CO_CURSO", "CO_MUNICIPIO", "TP_MODALIDADE_ENSINO",
         "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO", "TP_CATEGORIA_ADMINISTRATIVA"},
        {{"CONCLUINTES", each List.Sum([QT_CONC]), Int64.Type}}),

    // 5. Nomes padronizados do projeto
    Renomeado = Table.RenameColumns(Agrupado, {{"NU_ANO_CENSO", "ANO"}}),

    // 6. Nulos documentados (mesma convenção de 2025):
    //    CO_MUNICIPIO nulo = EaD no exterior ou Área Básica -> -1
    //    TP_GRAU_ACADEMICO nulo = Área Básica ou sequencial -> -1
    SemNulos = Table.ReplaceValue(Renomeado, null, -1, Replacer.ReplaceValue,
        {"CO_MUNICIPIO", "TP_GRAU_ACADEMICO"})
in
    SemNulos

// ============================================================
// CTRL_Concluintes_2024
// ============================================================
let
    T = Table.Buffer(stg_Concluintes_2024),
    Linhas = Table.RowCount(T),
    SemMunicipio = Table.SelectRows(T, each [CO_MUNICIPIO] = -1),
    ChavesDistintas = Table.RowCount(Table.Distinct(Table.SelectColumns(T, {"ANO", "CO_CURSO", "CO_MUNICIPIO"}))),
    Resultado = #table(
        {"Controle", "Obtido", "Esperado"},
        {
            {"Linhas", Linhas, 709030},
            {"Soma de concluintes", List.Sum(T[CONCLUINTES]), 1333988},
            {"Linhas sem município (-1)", Table.RowCount(SemMunicipio), 459},
            {"Concluintes sem município (-1)", List.Sum(SemMunicipio[CONCLUINTES]), 473},
            {"Chaves repetidas (ano + curso + município)", Linhas - ChavesDistintas, 0}
        }
    ),
    ComStatus = Table.AddColumn(Resultado, "OK", each [Obtido] = [Esperado], type logical)
in
    ComStatus

// ============================================================
// CTRL_Fato_Concluintes
// ============================================================
let
    T = Table.Buffer(Table.SelectColumns(Fato_Concluintes, {"ANO", "CO_CURSO", "CO_MUNICIPIO", "CONCLUINTES"})),
    PorAno = Table.Group(T, {"ANO"}, {
        {"Linhas", each Table.RowCount(_), Int64.Type},
        {"Concluintes", each List.Sum([CONCLUINTES]), Int64.Type},
        // Chave ano + curso + município repetida indicaria arquivo duplicado na pasta
        {"ChavesRepetidas", each Table.RowCount(_) - Table.RowCount(Table.Distinct(Table.SelectColumns(_, {"CO_CURSO", "CO_MUNICIPIO"}))), Int64.Type}
    }),
    // Valores da auditoria feita direto nos arquivos originais (graduação + sequencial)
    Esperado = #table({"ANO_ESPERADO", "LinhasEsperadas", "ConcluintesEsperados"}, {
        {2009, 51297, 967558}, {2010, 53259, 980662}, {2011, 56690, 1022711}, {2012, 62704, 1056069},
        {2013, 64865, 994812}, {2014, 72201, 1030520}, {2015, 79680, 1152458}, {2016, 91202, 1170960},
        {2017, 117686, 1201145}, {2018, 179712, 1264778}, {2019, 248608, 1250239}, {2020, 338571, 1278755},
        {2021, 437162, 1327325}, {2022, 563812, 1287635}, {2023, 661034, 1374789}, {2024, 709030, 1333988},
        {2025, 731842, 1342223}
    }),
    Juntos = Table.NestedJoin(Esperado, {"ANO_ESPERADO"}, PorAno, {"ANO"}, "Obtido", JoinKind.FullOuter),
    Expandido = Table.ExpandTableColumn(Juntos, "Obtido", {"ANO", "Linhas", "Concluintes", "ChavesRepetidas"}),
    ComStatus = Table.AddColumn(Expandido, "OK", each
        [Linhas] = [LinhasEsperadas] and [Concluintes] = [ConcluintesEsperados] and [ChavesRepetidas] = 0, type logical),
    Ordenado = Table.Sort(ComStatus, {{"ANO_ESPERADO", Order.Ascending}})
in
    Ordenado

// ============================================================
// CTRL_Integridade_Codigos
// ============================================================
let
    F = Table.Buffer(Table.SelectColumns(Fato_Concluintes,
        {"ANO", "TP_MODALIDADE_ENSINO", "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO", "TP_CATEGORIA_ADMINISTRATIVA"})),
    // Conta linhas da fato cujo código NÃO existe na dimensão (deve ser 0)
    SemPar = (coluna as text, dimensao as table) as number =>
        Table.RowCount(Table.NestedJoin(F, {coluna}, dimensao, {coluna}, "x", JoinKind.LeftAnti)),
    Resultado = #table({"Dimensão", "Linhas sem correspondência", "Esperado"}, {
        {"Dim_Calendario", SemPar("ANO", Dim_Calendario), 0},
        {"Dim_Modalidade", SemPar("TP_MODALIDADE_ENSINO", Dim_Modalidade), 0},
        {"Dim_Grau", SemPar("TP_GRAU_ACADEMICO", Dim_Grau), 0},
        {"Dim_Nivel", SemPar("TP_NIVEL_ACADEMICO", Dim_Nivel), 0},
        {"Dim_Categoria", SemPar("TP_CATEGORIA_ADMINISTRATIVA", Dim_Categoria), 0}
    }),
    ComStatus = Table.AddColumn(Resultado, "OK", each [#"Linhas sem correspondência"] = [Esperado], type logical)
in
    ComStatus

// ============================================================
// CTRL_Integridade_Dimensoes
// ============================================================
let
    F = Table.Buffer(Table.SelectColumns(Fato_Concluintes, {"CO_IES", "CO_CURSO", "CO_MUNICIPIO"})),
    Ies = Table.Buffer(Dim_IES),
    Curso = Table.Buffer(Dim_Curso),
    Mun = Table.Buffer(Dim_Municipio),
    // Linhas da fato cuja chave NÃO existe na dimensão (deve ser 0)
    SemPar = (coluna as text, dimensao as table) as number =>
        Table.RowCount(Table.NestedJoin(F, {coluna}, Table.SelectColumns(dimensao, {coluna}), {coluna}, "x", JoinKind.LeftAnti)),
    // Chaves repetidas na dimensão (deve ser 0: a relação precisa ser um-para-muitos)
    Repetidas = (dimensao as table, coluna as text) as number =>
        Table.RowCount(dimensao) - List.Count(List.Distinct(Table.Column(dimensao, coluna))),
    // Valores esperados da auditoria 2009-2025 (códigos distintos em todos os arquivos)
    Resultado = #table({"Controle", "Obtido", "Esperado"}, {
        {"Dim_IES - linhas", Table.RowCount(Ies), 3831},
        {"Dim_IES - chaves repetidas", Repetidas(Ies, "CO_IES"), 0},
        {"Fato sem IES correspondente", SemPar("CO_IES", Ies), 0},
        {"Dim_Curso - linhas", Table.RowCount(Curso), 73057},
        {"Dim_Curso - chaves repetidas", Repetidas(Curso, "CO_CURSO"), 0},
        {"Fato sem curso correspondente", SemPar("CO_CURSO", Curso), 0},
        {"Dim_Municipio - linhas (com o -1)", Table.RowCount(Mun), 3857},
        {"Dim_Municipio - chaves repetidas", Repetidas(Mun, "CO_MUNICIPIO"), 0},
        {"Fato sem município correspondente", SemPar("CO_MUNICIPIO", Mun), 0}
    }),
    ComStatus = Table.AddColumn(Resultado, "OK", each [Obtido] = [Esperado], type logical)
in
    ComStatus

// ============================================================
// fnConcluintesFormatoCursos
// ============================================================
// Trata UM arquivo MICRODADOS_CADASTRO_CURSOS_<ano>.CSV (formato de 2009 a 2024)
// e devolve concluintes no nível ano x curso x município, igual a stg_Concluintes_2025.
// Auditoria 2009-2024: mesmas colunas em todos os anos; separador ";";
// codificação Windows-1252 (2010 tem o caractere "–", fora do Latin-1).
(conteudo as binary) as table =>
let
    Fonte = Csv.Document(conteudo, [Delimiter = ";", Encoding = 1252, QuoteStyle = QuoteStyle.Csv]),
    ComCabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),

    // 1. Só as colunas usadas. Não muda o número de linhas.
    Colunas = Table.SelectColumns(ComCabecalho, {
        "NU_ANO_CENSO", "TP_DIMENSAO", "CO_IES", "CO_CURSO", "CO_MUNICIPIO",
        "TP_MODALIDADE_ENSINO", "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO",
        "TP_CATEGORIA_ADMINISTRATIVA", "QT_CONC"
    }),

    // 2. Remove TP_DIMENSAO = 3 (EaD só com total Brasil): concluintes nulos ou 0 em todos os anos.
    SemDimensao3 = Table.SelectRows(Colunas, each [TP_DIMENSAO] <> "3"),
    SemDimensao = Table.RemoveColumns(SemDimensao3, {"TP_DIMENSAO"}),

    // 3. O arquivo de 2022 grava "não aplicável" como 0 (nos outros anos o campo vem vazio).
    //    0 não é código válido de município nem de grau: vira vazio, como nos demais anos.
    ZeroComoVazio = Table.ReplaceValue(SemDimensao, "0", "", Replacer.ReplaceValue, {"CO_MUNICIPIO", "TP_GRAU_ACADEMICO"}),

    // 4. Tipagem explícita. Campos vazios viram null.
    Tipado = Table.TransformColumnTypes(ZeroComoVazio, {
        {"NU_ANO_CENSO", Int64.Type}, {"CO_IES", Int64.Type}, {"CO_CURSO", Int64.Type},
        {"CO_MUNICIPIO", Int64.Type}, {"TP_MODALIDADE_ENSINO", Int64.Type},
        {"TP_GRAU_ACADEMICO", Int64.Type}, {"TP_NIVEL_ACADEMICO", Int64.Type},
        {"TP_CATEGORIA_ADMINISTRATIVA", Int64.Type}, {"QT_CONC", Int64.Type}
    }),

    // 5. Ano x curso x município (nos arquivos auditados, já vem nesse nível: linhas não mudam).
    Agrupado = Table.Group(Tipado,
        {"NU_ANO_CENSO", "CO_IES", "CO_CURSO", "CO_MUNICIPIO", "TP_MODALIDADE_ENSINO",
         "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO", "TP_CATEGORIA_ADMINISTRATIVA"},
        {{"CONCLUINTES", each List.Sum([QT_CONC]), Int64.Type}}),

    Renomeado = Table.RenameColumns(Agrupado, {{"NU_ANO_CENSO", "ANO"}}),

    // 6. Nulos documentados (convenção do projeto): município ou grau sem valor -> -1
    SemNulos = Table.ReplaceValue(Renomeado, null, -1, Replacer.ReplaceValue,
        {"CO_MUNICIPIO", "TP_GRAU_ACADEMICO"})
in
    SemNulos

// ============================================================
// Arquivos_Cursos
// ============================================================
let
    // Lista os arquivos MICRODADOS_CADASTRO_CURSOS_<ano>.CSV em qualquer subpasta de PastaRaiz.
    // Para incluir um ano novo do mesmo formato, basta descompactá-lo na pasta e atualizar.
    Arquivos = Folder.Files(PastaRaiz),
    SoCursos = Table.SelectRows(Arquivos, each
        Text.StartsWith(Text.Upper([Name]), "MICRODADOS_CADASTRO_CURSOS_") and Text.EndsWith(Text.Upper([Name]), ".CSV")),
    // O ano está nas 4 posições após "MICRODADOS_CADASTRO_CURSOS_" (27 caracteres)
    ComAno = Table.AddColumn(SoCursos, "ANO", each Number.From(Text.Middle([Name], 27, 4)), Int64.Type),
    // Formato "cadastro de cursos": 2009 a 2024. 2025 usa a tabela de alunos (stg_Concluintes_2025).
    Periodo = Table.SelectRows(ComAno, each [ANO] >= 2009 and [ANO] <= 2024),
    Resultado = Table.SelectColumns(Periodo, {"ANO", "Name", "Folder Path", "Content"})
in
    Resultado

// ============================================================
// stg_Concluintes_Historico
// ============================================================
let
    // Aplica fnConcluintesFormatoCursos a cada arquivo de Arquivos_Cursos (2009 a 2024)
    // e empilha os anos. Linhas finais = soma das linhas de cada ano.
    Arquivos = Arquivos_Cursos,
    ComDados = Table.AddColumn(Arquivos, "Dados", each fnConcluintesFormatoCursos([Content]), type table),
    Combinado = Table.Combine(ComDados[Dados])
in
    Combinado

// ============================================================
// Fato_Concluintes (tabela do modelo)
// ============================================================
let
    // Empilha os anos já padronizados (mesmas colunas, mesmo nível: ano x curso x município).
    // 2009-2024: formato "cadastro de cursos" (stg_Concluintes_Historico)
    // 2025: tabela de alunos, nível 3 (stg_Concluintes_2025)
    // Não cruza tabelas: linhas finais = soma das linhas de cada ano.
    Combinado = Table.Combine({stg_Concluintes_Historico, stg_Concluintes_2025}),

    // Tipagem explícita da tabela que vai para o modelo
    Tipado = Table.TransformColumnTypes(Combinado, {
        {"ANO", Int64.Type}, {"CO_IES", Int64.Type}, {"CO_CURSO", Int64.Type},
        {"CO_MUNICIPIO", Int64.Type}, {"TP_MODALIDADE_ENSINO", Int64.Type},
        {"TP_GRAU_ACADEMICO", Int64.Type}, {"TP_NIVEL_ACADEMICO", Int64.Type},
        {"TP_CATEGORIA_ADMINISTRATIVA", Int64.Type}, {"CONCLUINTES", Int64.Type}
    })
in
    Tipado

// ============================================================
// Dim_Modalidade (tabela do modelo)
// ============================================================
let
    // Dicionário 2025, TP_MODALIDADE_ENSINO. A categoria 3 existe só a partir de 2025.
    Tabela = #table(
        type table [TP_MODALIDADE_ENSINO = Int64.Type, MODALIDADE = text, MODALIDADE_CURTA = text],
        {
            {1, "Presencial", "Presencial"},
            {2, "Curso a distância", "EaD"},
            {3, "Semipresencial", "Semipresencial"}
        })
in
    Tabela

// ============================================================
// Dim_Grau (tabela do modelo)
// ============================================================
let
    // Dicionário 2025, TP_GRAU_ACADEMICO. A categoria 4 vale só para 2009.
    // -1 é convenção do projeto para o grau nulo (Área Básica de Ingresso e sequenciais).
    Tabela = #table(
        type table [TP_GRAU_ACADEMICO = Int64.Type, GRAU = text, ORDEM = Int64.Type],
        {
            {1, "Bacharelado", 1},
            {2, "Licenciatura", 2},
            {3, "Tecnológico", 3},
            {4, "Bacharelado e Licenciatura", 4},
            {-1, "Não aplicável", 5}
        })
in
    Tabela

// ============================================================
// Dim_Nivel (tabela do modelo)
// ============================================================
let
    // Dicionário 2025, TP_NIVEL_ACADEMICO
    Tabela = #table(
        type table [TP_NIVEL_ACADEMICO = Int64.Type, NIVEL_ACADEMICO = text],
        {
            {1, "Graduação"},
            {2, "Sequencial de Formação Específica"}
        })
in
    Tabela

// ============================================================
// Dim_Categoria (tabela do modelo)
// ============================================================
let
    // Dicionário 2025, TP_CATEGORIA_ADMINISTRATIVA e TP_REDE.
    // Rede pública = categorias 1, 2, 3 e 7. Categorias 6, 8 e 9 só em 2009; 7 a partir de 2012.
    // CATEGORIA_OFICIAL: nas estatísticas oficiais, a rede pública municipal engloba as categorias 3 e 7.
    Tabela = #table(
        type table [TP_CATEGORIA_ADMINISTRATIVA = Int64.Type, CATEGORIA = text, CATEGORIA_OFICIAL = text, REDE = text],
        {
            {1, "Pública Federal", "Pública Federal", "Pública"},
            {2, "Pública Estadual", "Pública Estadual", "Pública"},
            {3, "Pública Municipal", "Pública Municipal", "Pública"},
            {4, "Privada com fins lucrativos", "Privada com fins lucrativos", "Privada"},
            {5, "Privada sem fins lucrativos", "Privada sem fins lucrativos", "Privada"},
            {6, "Privada - Particular em sentido estrito", "Privada - Particular em sentido estrito", "Privada"},
            {7, "Especial", "Pública Municipal", "Pública"},
            {8, "Privada comunitária", "Privada comunitária", "Privada"},
            {9, "Privada confessional", "Privada confessional", "Privada"}
        })
in
    Tabela

// ============================================================
// Dim_Calendario (tabela do modelo)
// ============================================================
let
    // Um ano por linha, de 2009 a 2025 (período do projeto)
    Anos = {2009..2025},
    Tabela = Table.FromList(Anos, Splitter.SplitByNothing(), type table [ANO = Int64.Type]),
    ComTexto = Table.AddColumn(Tabela, "ANO_TEXTO", each Text.From([ANO]), type text)
in
    ComTexto

// ============================================================
// Dim_IES (tabela do modelo)
// ============================================================
let
    // Cadastro de IES de todas as edições (2009 a 2025). Quando a IES aparece em mais de um ano,
    // fica o cadastro mais recente (nome, sigla, organização e sede).
    Colunas = {"CO_IES", "NO_IES", "SG_IES", "TP_ORGANIZACAO_ACADEMICA", "CO_MUNICIPIO_IES", "NO_MUNICIPIO_IES", "SG_UF_IES"},
    // 2009 a 2024: MICRODADOS_CADASTRO_IES_<ano>.CSV (até 2021) ou MICRODADOS_ED_SUP_IES_<ano>.CSV (desde 2022)
    Arquivos = Folder.Files(PastaRaiz),
    SoIes = Table.SelectRows(Arquivos, each
        (Text.StartsWith(Text.Upper([Name]), "MICRODADOS_CADASTRO_IES_") or Text.StartsWith(Text.Upper([Name]), "MICRODADOS_ED_SUP_IES_"))
        and Text.EndsWith(Text.Upper([Name]), ".CSV")),
    ComAno = Table.AddColumn(SoIes, "ANO_CADASTRO", each Number.From(Text.Middle([Name], Text.Length([Name]) - 8, 4)), Int64.Type),
    Periodo = Table.SelectRows(ComAno, each [ANO_CADASTRO] >= 2009 and [ANO_CADASTRO] <= 2024),
    ComDados = Table.AddColumn(Periodo, "Dados", each
        Table.SelectColumns(Table.PromoteHeaders(Csv.Document([Content], [Delimiter = ";", Encoding = 1252, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true]), Colunas)),
    Historico = Table.ExpandTableColumn(Table.SelectColumns(ComDados, {"ANO_CADASTRO", "Dados"}), "Dados", Colunas),
    // 2025: tabela de IES em UTF-8
    Ies2025 = Table.AddColumn(
        Table.SelectColumns(fnLerCsvInep(PastaRaiz & "\2025\microdados_censo_educacao_superior_2025\dados\ces2025_microdados_tabela_ies.csv", 65001), Colunas),
        "ANO_CADASTRO", each 2025, Int64.Type),
    Combinado = Table.Combine({Ies2025, Historico}),
    Tipado = Table.TransformColumnTypes(Combinado, {
        {"CO_IES", Int64.Type}, {"TP_ORGANIZACAO_ACADEMICA", Int64.Type}, {"CO_MUNICIPIO_IES", Int64.Type}, {"ANO_CADASTRO", Int64.Type},
        {"NO_IES", type text}, {"SG_IES", type text}, {"NO_MUNICIPIO_IES", type text}, {"SG_UF_IES", type text}}),
    // Ordena do ano mais recente para o mais antigo e mantém a primeira ocorrência de cada CO_IES
    Ordenado = Table.Buffer(Table.Sort(Tipado, {{"CO_IES", Order.Ascending}, {"ANO_CADASTRO", Order.Descending}})),
    Unico = Table.Distinct(Ordenado, {"CO_IES"}),
    // Rótulos do dicionário (TP_ORGANIZACAO_ACADEMICA)
    Organizacao = Table.AddColumn(Unico, "ORGANIZACAO_ACADEMICA", each
        if [TP_ORGANIZACAO_ACADEMICA] = 1 then "Universidade"
        else if [TP_ORGANIZACAO_ACADEMICA] = 2 then "Centro Universitário"
        else if [TP_ORGANIZACAO_ACADEMICA] = 3 then "Faculdade"
        else if [TP_ORGANIZACAO_ACADEMICA] = 4 then "Instituto Federal de Educação, Ciência e Tecnologia"
        else if [TP_ORGANIZACAO_ACADEMICA] = 5 then "Centro Federal de Educação Tecnológica"
        else null, type text),
    // Há nomes de IES repetidos entre instituições diferentes: o rótulo inclui o código
    Rotulo = Table.AddColumn(Organizacao, "IES_ROTULO", each [NO_IES] & " (" & Text.From([CO_IES]) & ")", type text)
in
    Rotulo

// ============================================================
// Dim_Curso (tabela do modelo)
// ============================================================
let
    // Cadastro de cursos de todas as edições (2009 a 2025). Quando o curso aparece em mais de um ano,
    // fica o cadastro mais recente (nome e classificação Cine).
    Colunas = {"CO_CURSO", "NO_CURSO", "CO_CINE_ROTULO", "NO_CINE_ROTULO", "CO_CINE_AREA_GERAL", "NO_CINE_AREA_GERAL",
               "CO_CINE_AREA_ESPECIFICA", "NO_CINE_AREA_ESPECIFICA", "CO_CINE_AREA_DETALHADA", "NO_CINE_AREA_DETALHADA"},
    // 2009 a 2024: arquivos de cursos (um por curso e município: Distinct deixa um por curso)
    ComDados = Table.AddColumn(Arquivos_Cursos, "Dados", each
        let
            T = Table.PromoteHeaders(Csv.Document([Content], [Delimiter = ";", Encoding = 1252, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true]),
            // No arquivo de 2020 a coluna se chama CO_CINE_ROTULO2 (auditoria); nos demais, CO_CINE_ROTULO
            Ajustado = Table.RenameColumns(T, {{"CO_CINE_ROTULO2", "CO_CINE_ROTULO"}}, MissingField.Ignore)
        in
            Table.Distinct(Table.SelectColumns(Ajustado, Colunas))),
    Historico = Table.ExpandTableColumn(
        Table.RenameColumns(Table.SelectColumns(ComDados, {"ANO", "Dados"}), {{"ANO", "ANO_CADASTRO"}}), "Dados", Colunas),
    // 2025: tabela de cursos em UTF-8, localizada pela mesma leitura de pasta (uma única fonte de dados)
    Arquivo2025 = Table.SelectRows(Folder.Files(PastaRaiz), each Text.Lower([Name]) = "ces2025_microdados_tabela_curso.csv"){0}[Content],
    Tabela2025 = Table.PromoteHeaders(Csv.Document(Arquivo2025, [Delimiter = ";", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true]),
    Curso2025 = Table.AddColumn(Table.SelectColumns(Tabela2025, Colunas), "ANO_CADASTRO", each 2025, Int64.Type),
    Combinado = Table.Combine({Curso2025, Historico}),
    // De 2009 a 2024 o código Cine vem entre aspas duplas no arquivo (ex.: "0011A09").
    // As aspas são removidas; o código não muda.
    SemAspas = Table.TransformColumns(Combinado, {
        {"CO_CINE_ROTULO", each if _ = null then null else Text.Remove(_, """"), type text},
        {"CO_CINE_AREA_GERAL", each if _ = null then null else Text.Remove(_, """"), type text},
        {"CO_CINE_AREA_ESPECIFICA", each if _ = null then null else Text.Remove(_, """"), type text},
        {"CO_CINE_AREA_DETALHADA", each if _ = null then null else Text.Remove(_, """"), type text}}),
    Tipado = Table.TransformColumnTypes(SemAspas, {
        {"CO_CURSO", Int64.Type}, {"ANO_CADASTRO", Int64.Type}, {"NO_CURSO", type text}, {"NO_CINE_ROTULO", type text},
        {"NO_CINE_AREA_GERAL", type text}, {"NO_CINE_AREA_ESPECIFICA", type text}, {"NO_CINE_AREA_DETALHADA", type text}}),
    Ordenado = Table.Buffer(Table.Sort(Tipado, {{"CO_CURSO", Order.Ascending}, {"ANO_CADASTRO", Order.Descending}})),
    Unico = Table.Distinct(Ordenado, {"CO_CURSO"})
in
    Unico

// ============================================================
// Dim_Municipio (tabela do modelo)
// ============================================================
let
    // Municípios que aparecem nos dados de concluintes de todas as edições (2009 a 2025).
    // 2009-2024: arquivos de cursos (município do local de oferta), sem TP_DIMENSAO = 3.
    // 2025: tabela de alunos, nível 3 (município do local de oferta).
    // Uma única leitura da pasta para todos os anos (evita misturar fontes na mesma consulta)
    Arquivos = Folder.Files(PastaRaiz),
    Geo = {"CO_MUNICIPIO", "NO_MUNICIPIO", "IN_CAPITAL", "CO_UF", "SG_UF", "NO_UF", "CO_REGIAO", "NO_REGIAO"},
    SoCursos = Table.SelectRows(Arquivos, each
        Text.StartsWith(Text.Upper([Name]), "MICRODADOS_CADASTRO_CURSOS_") and Text.EndsWith(Text.Upper([Name]), ".CSV")),
    ComAno = Table.AddColumn(SoCursos, "ANO_CADASTRO", each Number.From(Text.Middle([Name], 27, 4)), Int64.Type),
    Periodo = Table.SelectRows(ComAno, each [ANO_CADASTRO] >= 2009 and [ANO_CADASTRO] <= 2024),
    ComDados = Table.AddColumn(Periodo, "Dados", each
        let
            T = Table.PromoteHeaders(Csv.Document([Content], [Delimiter = ";", Encoding = 1252, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true]),
            // Sem município: vazio (2009-2021, 2023-2024) ou 0 (2022), conforme auditoria
            Validos = Table.SelectRows(T, each [TP_DIMENSAO] <> "3" and [CO_MUNICIPIO] <> "" and [CO_MUNICIPIO] <> "0")
        in
            Table.Distinct(Table.SelectColumns(Validos, Geo))),
    Historico = Table.ExpandTableColumn(Table.SelectColumns(ComDados, {"ANO_CADASTRO", "Dados"}), "Dados", Geo),
    // 2025: tabela de alunos em UTF-8, nível 3
    Arquivo2025 = Table.SelectRows(Arquivos, each Text.Lower([Name]) = "ces2025_microdados_tabela_aluno.csv"){0}[Content],
    Aluno2025 = Table.PromoteHeaders(Csv.Document(Arquivo2025, [Delimiter = ";", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]), [PromoteAllScalars = true]),
    Geo2025 = Table.SelectColumns(
        Table.SelectRows(Table.SelectColumns(Aluno2025, {"TP_NIVEL_AGREGACAO", "CO_MUNICIPIO_LO", "NO_MUNICIPIO_LO", "IN_CAPITAL_LO", "CO_UF_LO", "SG_UF_LO", "NO_UF_LO", "CO_REGIAO_LO", "NO_REGIAO_LO"}),
            each [TP_NIVEL_AGREGACAO] = "3" and [CO_MUNICIPIO_LO] <> ""),
        {"CO_MUNICIPIO_LO", "NO_MUNICIPIO_LO", "IN_CAPITAL_LO", "CO_UF_LO", "SG_UF_LO", "NO_UF_LO", "CO_REGIAO_LO", "NO_REGIAO_LO"}),
    Mun2025 = Table.AddColumn(
        Table.Distinct(Table.RenameColumns(Geo2025, {
            {"CO_MUNICIPIO_LO", "CO_MUNICIPIO"}, {"NO_MUNICIPIO_LO", "NO_MUNICIPIO"}, {"IN_CAPITAL_LO", "IN_CAPITAL"},
            {"CO_UF_LO", "CO_UF"}, {"SG_UF_LO", "SG_UF"}, {"NO_UF_LO", "NO_UF"}, {"CO_REGIAO_LO", "CO_REGIAO"}, {"NO_REGIAO_LO", "NO_REGIAO"}})),
        "ANO_CADASTRO", each 2025, Int64.Type),
    Combinado = Table.Combine({Mun2025, Historico}),
    Tipado = Table.TransformColumnTypes(Combinado, {
        {"CO_MUNICIPIO", Int64.Type}, {"NO_MUNICIPIO", type text}, {"IN_CAPITAL", Int64.Type}, {"ANO_CADASTRO", Int64.Type},
        {"CO_UF", Int64.Type}, {"SG_UF", type text}, {"NO_UF", type text}, {"CO_REGIAO", Int64.Type}, {"NO_REGIAO", type text}}),
    // Nome mais recente de cada município (ex.: municípios renomeados entre edições)
    Ordenado = Table.Buffer(Table.Sort(Tipado, {{"CO_MUNICIPIO", Order.Ascending}, {"ANO_CADASTRO", Order.Descending}})),
    Unico = Table.Distinct(Ordenado, {"CO_MUNICIPIO"}),
    // Membro -1 = convenção do projeto para local de oferta no exterior / sem município
    Exterior = #table(Table.ColumnNames(Unico),
        {{-1, "Exterior / não informado", 0, -1, "EXT", "Exterior / não informado", -1, "Exterior / não informado", null}}),
    ComExterior = Table.Combine({Unico, Exterior}),
    Tipado2 = Table.TransformColumnTypes(ComExterior, {
        {"CO_MUNICIPIO", Int64.Type}, {"IN_CAPITAL", Int64.Type}, {"CO_UF", Int64.Type}, {"CO_REGIAO", Int64.Type}, {"ANO_CADASTRO", Int64.Type}}),
    // Nomes de município se repetem entre estados: rótulo com a UF
    Rotulo = Table.AddColumn(Tipado2, "MUNICIPIO_UF", each if [CO_MUNICIPIO] = -1 then [NO_MUNICIPIO] else [NO_MUNICIPIO] & " - " & [SG_UF], type text),
    // Texto para o visual de mapa
    LocalMapa = Table.AddColumn(Rotulo, "LOCAL_MAPA", each if [CO_MUNICIPIO] = -1 then null else [NO_MUNICIPIO] & ", " & [SG_UF] & ", Brasil", type text)
in
    LocalMapa

// ============================================================
// Dim_Perfil (tabela do modelo)
// ============================================================
let
	// Categorias de gênero, idade e cor/raça dos concluintes (dicionário do INEP, variáveis QT_CONC_*).
	// CO_PERFIL é convenção do projeto: liga a tabela à Fato_Perfil e define a ordem nos gráficos.
	Tabela = #table(
		type table [CO_PERFIL = Int64.Type, VARIAVEL_INEP = text, TIPO = text, CATEGORIA = text],
		{
			{11, "QT_CONC_FEM", "Gênero", "Feminino"},
			{12, "QT_CONC_MASC", "Gênero", "Masculino"},
			{21, "QT_CONC_0_17", "Idade", "Até 17 anos"},
			{22, "QT_CONC_18_24", "Idade", "18 a 24 anos"},
			{23, "QT_CONC_25_29", "Idade", "25 a 29 anos"},
			{24, "QT_CONC_30_34", "Idade", "30 a 34 anos"},
			{25, "QT_CONC_35_39", "Idade", "35 a 39 anos"},
			{26, "QT_CONC_40_49", "Idade", "40 a 49 anos"},
			{27, "QT_CONC_50_59", "Idade", "50 a 59 anos"},
			{28, "QT_CONC_60_MAIS", "Idade", "60 anos ou mais"},
			{31, "QT_CONC_BRANCA", "Cor/raça", "Branca"},
			{32, "QT_CONC_PARDA", "Cor/raça", "Parda"},
			{33, "QT_CONC_PRETA", "Cor/raça", "Preta"},
			{34, "QT_CONC_AMARELA", "Cor/raça", "Amarela"},
			{35, "QT_CONC_INDIGENA", "Cor/raça", "Indígena"},
			{36, "QT_CONC_CORND", "Cor/raça", "Não declarada"}
		})
in
	Tabela

// ============================================================
// Fato_Perfil (tabela do modelo)
// ============================================================
let
	// Concluintes por gênero, idade e cor/raça: ano x curso x município x categoria de perfil.
	// Só 2009 a 2024. Em 2025 o INEP oculta quantidades de 3 ou menos, e o perfil fica incompleto.
	// ATENÇÃO: cada concluinte aparece 3 vezes (gênero, idade e cor/raça). Use só as medidas prontas.

	// Lista das 16 variáveis e o código de cada uma, a partir da Dim_Perfil
	Perfil = Table.Buffer(Table.SelectColumns(Dim_Perfil, {"VARIAVEL_INEP", "CO_PERFIL"})),
	Variaveis = List.Buffer(Perfil[VARIAVEL_INEP]),
	Codigos = Record.FromList(Perfil[CO_PERFIL], Variaveis),
	Chaves = {"NU_ANO_CENSO", "CO_IES", "CO_CURSO", "CO_MUNICIPIO", "TP_MODALIDADE_ENSINO",
			  "TP_GRAU_ACADEMICO", "TP_NIVEL_ACADEMICO", "TP_CATEGORIA_ADMINISTRATIVA"},

	// Trata um arquivo. Mesmas regras de fnConcluintesFormatoCursos.
	LerArquivo = (conteudo as binary) as table =>
		let
			Fonte = Csv.Document(conteudo, [Delimiter = ";", Encoding = 1252, QuoteStyle = QuoteStyle.Csv]),
			ComCabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),
			Colunas = Table.SelectColumns(ComCabecalho, Chaves & {"TP_DIMENSAO", "QT_CONC"} & Variaveis),

			// Remove TP_DIMENSAO = 3 (sem concluintes) e cursos sem nenhum concluinte
			ComConcluintes = Table.SelectRows(Colunas, each
				[TP_DIMENSAO] <> "3" and [QT_CONC] <> "" and [QT_CONC] <> "0"),
			SemAuxiliares = Table.RemoveColumns(ComConcluintes, {"TP_DIMENSAO", "QT_CONC"}),

			// 2022 grava "não aplicável" como 0: vira vazio, como nos demais anos
			ZeroComoVazio = Table.ReplaceValue(SemAuxiliares, "0", "", Replacer.ReplaceValue, {"CO_MUNICIPIO", "TP_GRAU_ACADEMICO"}),

			// As 16 colunas viram linhas; categorias com zero concluintes são descartadas
			EmLinhas = Table.Unpivot(ZeroComoVazio, Variaveis, "VARIAVEL_INEP", "CONCLUINTES"),
			SemZeros = Table.SelectRows(EmLinhas, each [CONCLUINTES] <> "" and [CONCLUINTES] <> "0")
		in
			SemZeros,

	ComDados = Table.AddColumn(Arquivos_Cursos, "Dados", each LerArquivo([Content]), type table),
	Combinado = Table.Combine(ComDados[Dados]),

	// Troca o nome da variável pelo código numérico (tabela mais leve)
	ComCodigo = Table.TransformColumns(Combinado, {{"VARIAVEL_INEP", each Record.Field(Codigos, _), Int64.Type}}),
	Renomeado = Table.RenameColumns(ComCodigo, {{"NU_ANO_CENSO", "ANO"}, {"VARIAVEL_INEP", "CO_PERFIL"}}),
	Tipado = Table.TransformColumnTypes(Renomeado, {
		{"ANO", Int64.Type}, {"CO_IES", Int64.Type}, {"CO_CURSO", Int64.Type}, {"CO_MUNICIPIO", Int64.Type},
		{"TP_MODALIDADE_ENSINO", Int64.Type}, {"TP_GRAU_ACADEMICO", Int64.Type}, {"TP_NIVEL_ACADEMICO", Int64.Type},
		{"TP_CATEGORIA_ADMINISTRATIVA", Int64.Type}, {"CONCLUINTES", Int64.Type}
	}),
	// Município ou grau sem valor -> -1 (convenção do projeto)
	SemNulos = Table.ReplaceValue(Tipado, null, -1, Replacer.ReplaceValue, {"CO_MUNICIPIO", "TP_GRAU_ACADEMICO"})
in
	SemNulos
