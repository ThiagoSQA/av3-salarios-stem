# AV3 · Remuneração em Data Science e STEM

O projeto investiga como a remuneração anual total em dólares varia com experiência, escolaridade, gênero, empresa, cargo e área profissional nos registros do Levels.fyi. A medida principal é a mediana da remuneração total, que inclui componentes além do salário-base.

## Integrantes

| Integrante | Responsabilidade principal | Atividades atribuídas |
|---|---|---|
| Ana Perez | Documentação | Contextualizar o problema, apresentar a justificativa e os objetivos, pesquisar a origem dos dados, descrever a base e as variáveis, reunir os resultados para o relatório e editar o vídeo de apresentação. |
| Reinaldo Ribeiro | Preparação dos dados | Importar a base, verificar dimensões e tipos, investigar ausências, duplicatas, inconsistências e outliers, tratar os dados, avaliar a necessidade de normalização e calcular as estatísticas descritivas gerais. |
| Guilherme de Souza | Análise estatística | Calcular média, mediana e desvio-padrão por grupo, investigar a relação entre experiência e remuneração, comparar níveis de escolaridade, calcular a correlação de Pearson quando adequada, criar gráficos e interpretar os resultados. |
| Thiago Andrade | Análise comparativa | Comparar a remuneração por gênero, empresa, cargo e área profissional, produzir tabelas e gráficos e interpretar os padrões e diferenças observados. |
| Daniel Baruque | Relatório final | Elaborar o relatório escrito do projeto. |

## Base e versão

- Base original: [Data Science and STEM Salaries, de Jack Ogozaly, no Kaggle](https://www.kaggle.com/datasets/jackogozaly/data-science-and-stem-salaries).
- Arquivo efetivamente utilizado: [Levels_Fyi_Salary_Data.csv, cópia do GitHub indicada pelo grupo](https://raw.githubusercontent.com/Yashas-153/Data-Science-Stem-Salaries/refs/heads/main/Levels_Fyi_Salary_Data.csv). Acesso em 02/12/2026. São 62.642 registros e 29 colunas.
- Identificador SHA-256 dos bytes utilizados: `37b527b4d50cf7b057cabdc8cc1de3aa85da939d76c2f880ada8a50a86cb7bb9`. O script confere esse identificador tanto no download quanto na leitura local.

## Como reproduzir

Ambiente utilizado: Python 3.12.16, pandas 2.2.3, NumPy 2.3.5 e Matplotlib 3.10.8. Abra o terminal na pasta deste README. Execute, em ordem:

```bash
python -m pip install -r requirements.txt
python projeto.py
```

Na primeira execução, o script baixa a base para a pasta dados. Para executar sem download, coloque o CSV original em dados/Levels_Fyi_Salary_Data.csv. A sequência interna é preparação → experiência e escolaridade → comparações de mercado. O script salva a base preparada em dados/dados_limpos.csv.gz. Os arquivos CSV dos resultados abrem no Excel ou no pandas.

## Organização e resultados

| Arquivo ou função em projeto.py | Saídas em resultados/ | Conteúdo |
|---|---|---|
| preparar | ausentes.csv, auditoria.csv, descritivas.csv, outliers.png | Ausências na entrada, contagens de limpeza, resumo dos componentes e efeito do corte |
| experiencia_escolaridade | experiencia.csv/.png, correlacao.csv, dispersao.png | Medianas por faixa, correlação de Pearson e dispersão com reta ajustada em amostra de até 5.000 registros (semente 42) |
| experiencia_escolaridade | escolaridade.csv/.png, boxplot_escolaridade.png | Estatísticas por nível e distribuição da remuneração |
| mercado | genero.csv/.png, boxplot_genero.png | Comparação por gênero e distribuição nos grupos Male e Female |
| mercado | empresas.csv/.png, cargos.csv/.png, areas.csv/.png | Rankings por mediana e tamanhos dos grupos |
| mercado | genero_por_cargo.csv/.png | Medianas no mesmo cargo e diferença percentual relativa à mediana masculina |

### Leitura das tabelas

- Dos 62.642 registros, 62.579 chegaram às análises. Cinco saíram na validação dos campos essenciais e 58 ficaram acima do percentil 99,9 (US$ 1,2 milhão). O corte é uma escolha analítica e pode afetar os grupos mais bem remunerados. O IQR identificou 3.133 extremos antes do corte. Um valor extremo pode ser legítimo.
- Experiência e remuneração apresentaram correlação positiva moderada (r = 0,436). A maior mediana por faixa foi de US$ 290 mil entre profissionais com mais de 20 e até 30 anos de experiência. Entre os níveis de escolaridade analisados, doutorado teve a maior mediana (US$ 254 mil).
- Netflix apresentou a maior mediana entre empresas com pelo menos 100 registros (US$ 468,5 mil, 268 registros). Software Engineering Manager liderou entre os cargos (US$ 310 mil). Gestão teve a maior mediana entre as áreas definidas pelo grupo (US$ 247 mil).
- A mediana foi de US$ 185 mil em Male e US$ 175 mil em Female. A diferença de US$ 10 mil equivale a 5,41% da mediana masculina. Other teve mediana de US$ 195 mil em 400 registros. A comparação por cargo exige pelo menos 30 registros de cada um dos dois grupos comparados.

### Critérios e limites

As comparações exigem pelo menos 30 observações por grupo, ou 100 por empresa. Os gráficos de cargos e empresas mostram os dez maiores valores elegíveis. Os CSVs incluem todos os grupos elegíveis. Campos de gênero ou escolaridade ausentes são excluídos apenas do respectivo agrupamento. A escolaridade usa o grau mais alto indicado e recorre ao campo de texto quando necessário. A classificação de áreas usa palavras do título em ordem de prioridade, começando por “manager”. Os boxplots de escolaridade e gênero ocultam os pontos extremos apenas na visualização.

As diferenças descrevem a amostra de registros do Levels.fyi. Localidade, senioridade e composição das empresas podem influenciar os resultados, inclusive dentro de um mesmo cargo. A análise não identifica causas nem estima diferenças para todo o mercado.
