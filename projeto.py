"""Execute com python projeto.py. Os caminhos são relativos a este arquivo."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent
CSV = RAIZ / "dados" / "Levels_Fyi_Salary_Data.csv"
SAIDA = RAIZ / "resultados"
URL = "https://raw.githubusercontent.com/Yashas-153/Data-Science-Stem-Salaries/refs/heads/main/" + CSV.name
HASH = "37b527b4d50cf7b057cabdc8cc1de3aa85da939d76c2f880ada8a50a86cb7bb9"
TOTAL = "totalyearlycompensation"


def salvar_figura(nome):
    plt.tight_layout()
    plt.savefig(SAIDA / f"{nome}.png", dpi=140, bbox_inches="tight")
    plt.close()


def preparar():
    CSV.parent.mkdir(exist_ok=True)
    if not CSV.exists():
        with urlopen(URL, timeout=120) as resposta:
            conteudo = resposta.read()
        if sha256(conteudo).hexdigest() != HASH:
            raise ValueError("A versão disponível para download mudou.")
        CSV.write_bytes(conteudo)
    if sha256(CSV.read_bytes()).hexdigest() != HASH:
        raise ValueError("O CSV local difere da versão utilizada pelo grupo.")
    df = pd.read_csv(CSV)
    df.columns = df.columns.str.lower()
    auditoria = {"registros_originais": len(df)}
    pd.DataFrame({"quantidade": df.isna().sum(), "percentual": df.isna().mean()*100}).to_csv(SAIDA / "ausentes.csv")
    auditoria["duplicatas_exatas"] = df.duplicated().sum()
    df = df.drop_duplicates().copy()
    for campo in ["company", "title", "gender", "location", "tag"]:
        df[campo] = df[campo].str.strip().str.replace(r"\s+", " ", regex=True).replace("", pd.NA)
    df["company"] = df["company"].str.casefold()
    df["timestamp"] = pd.to_datetime(df["timestamp"], format="mixed", errors="coerce")
    valores = [TOTAL, "basesalary", "stockgrantvalue", "bonus"]
    for campo in valores + ["yearsofexperience"]:
        df[campo] = pd.to_numeric(df[campo], errors="coerce")
    auditoria["salario_base_nao_positivo"] = df["basesalary"].le(0).sum()
    df = df.dropna(subset=["company", "title", TOTAL])
    df = df.loc[df[TOTAL] > 0].copy()
    q1, q3 = df[TOTAL].quantile([.25, .75])
    iqr = q3 - q1
    auditoria["fora_do_iqr"] = (~df[TOTAL].between(q1-1.5*iqr, q3+1.5*iqr)).sum()
    teto = df[TOTAL].quantile(.999)
    auditoria["percentil_99_9_usd"] = teto
    antes = df[TOTAL]
    df = df.loc[df[TOTAL] <= teto].copy()
    auditoria["excluidos_acima_do_percentil"] = len(antes)-len(df)
    auditoria["registros_finais"] = len(df)
    pd.Series(auditoria, name="valor").to_csv(SAIDA / "auditoria.csv")
    plt.figure(figsize=(8, 4))
    plt.boxplot([antes, df[TOTAL]], tick_labels=["Antes do corte", "Após o corte"], vert=False)
    plt.xlabel("Remuneração anual total (USD)")
    salvar_figura("outliers")
    df["log_total"] = np.log1p(df[TOTAL])
    resumo = df[valores].describe().T
    resumo["assimetria"] = df[valores].skew()
    resumo.to_csv(SAIDA / "descritivas.csv")
    return df


def comparar(df, campo, nome, rotulo, minimo=30, limite=None):
    tabela = df.groupby(campo, observed=True)[TOTAL].agg(
        quantidade="count", media="mean", mediana="median", desvio_padrao="std")
    tabela = tabela.loc[tabela.quantidade >= minimo].sort_values("mediana", ascending=False)
    tabela.to_csv(SAIDA / f"{nome}.csv")
    grafico = tabela.head(limite) if limite else tabela
    if campo == "faixa":
        grafico = grafico.sort_index()
    ax = grafico.iloc[::-1].mediana.plot.barh(figsize=(9, 5), color="#357783")
    ax.set(xlabel="Remuneração anual mediana (USD)", ylabel="", title=rotulo)
    salvar_figura(nome)
    return tabela


def experiencia_escolaridade(df):
    exp = df.loc[df.yearsofexperience >= 0].copy()
    exp["faixa"] = pd.cut(exp.yearsofexperience, [-1, 1, 3, 5, 10, 15, 20, 30, np.inf],
                          labels=["Até 1", ">1 a 3", ">3 a 5", ">5 a 10", ">10 a 15", ">15 a 20", ">20 a 30", ">30"])
    comparar(exp, "faixa", "experiencia", "Experiência profissional (anos)")
    r = exp.yearsofexperience.corr(exp[TOTAL])
    pd.DataFrame([{"quantidade": len(exp), "pearson": r}]).to_csv(SAIDA / "correlacao.csv", index=False)
    amostra = exp.sample(min(5000, len(exp)), random_state=42)
    x, y = amostra.yearsofexperience, amostra[TOTAL]
    plt.scatter(x, y, alpha=.2, s=8)
    pontos = np.array([x.min(), x.max()])
    plt.plot(pontos, np.polyval(np.polyfit(x, y, 1), pontos), color="black")
    plt.xlabel("Anos de experiência")
    plt.ylabel("Remuneração anual total (USD)")
    salvar_figura("dispersao")
    niveis = {"doctorate_degree": "Doutorado", "masters_degree": "Mestrado",
              "bachelors_degree": "Bacharelado", "some_college": "Superior incompleto",
              "highschool": "Ensino médio"}
    df["escolaridade"] = df.education.replace(dict(zip(
        ["PhD", "Master's Degree", "Bachelor's Degree", "Some College", "Highschool"], niveis.values())))
    for indicador, nivel in reversed(niveis.items()):
        df.loc[df[indicador].eq(1), "escolaridade"] = nivel
    tabela = comparar(df, "escolaridade", "escolaridade", "Escolaridade informada")
    distribuicao(df, "escolaridade", tabela.index, "boxplot_escolaridade")


def distribuicao(df, campo, grupos, nome):
    plt.figure(figsize=(9, 4))
    plt.boxplot([df.loc[df[campo].eq(g), TOTAL] for g in grupos], tick_labels=list(grupos),
                vert=False, showfliers=False)
    plt.xlabel("Remuneração anual total (USD)")
    salvar_figura(nome)


def mercado(df):
    comparar(df, "gender", "genero", "Gênero informado")
    distribuicao(df, "gender", ["Male", "Female"], "boxplot_genero")
    comparar(df, "company", "empresas", "10 empresas com maior mediana", 100, 10)
    comparar(df, "title", "cargos", "10 cargos com maior mediana", limite=10)
    regras = {"manager": "Gestão", "data": "Dados", "software": "Desenvolvimento",
              "design": "Design", "hardware": "Hardware", "sales|marketing": "Comercial e marketing",
              "engineer": "Engenharia"}
    df["area"] = np.select([df.title.str.contains(k, case=False) for k in regras],
                           list(regras.values()), default="Outros")
    comparar(df, "area", "areas", "Áreas profissionais")
    grupos = df[df.gender.isin(["Male", "Female"])].groupby(["title", "gender"])[TOTAL]
    tabela = grupos.agg(["median", "count"]).query("count >= 30")["median"].unstack().dropna()
    tabela["diferenca_pct"] = 100*(tabela.Male-tabela.Female)/tabela.Male
    tabela.to_csv(SAIDA / "genero_por_cargo.csv")
    ax = tabela[["Male", "Female"]].plot.barh(figsize=(10, 6))
    ax.set(xlabel="Remuneração anual mediana (USD)", ylabel="Cargo")
    salvar_figura("genero_por_cargo")


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    dados = preparar()
    experiencia_escolaridade(dados)
    mercado(dados)
    dados.to_csv(CSV.parent / "dados_limpos.csv.gz", index=False)
    print(f"{len(dados):,} registros preparados. Tabelas e gráficos em {SAIDA}")
