"""Dados e convenções compartilhados pelos notebooks.

Os CSVs têm uma linha por sessão e servem só de entrada. Toda figura, tabela e texto dos notebooks
mostra resultados agregados por grupo, sem identificar participantes.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import Image, display

PASTA = Path(__file__).resolve().parent
DADOS = PASTA.parent / "dados_derivados"
FIGURAS = PASTA / "figuras"

SEM = "Sem indício explícito"
MENCAO = "Menção, uso indeterminado"
DECLARADO = "Ativação ou uso declarado"
REFERENCIA = "Referência original"
EVIDENCIAS = {
    "Sem indício explícito de uso": SEM,
    "Menção pelo participante, com uso indeterminado": MENCAO,
    "Ativação ou uso declarado pelo agente": DECLARADO,
}
GRUPOS = [SEM, MENCAO, DECLARADO, REFERENCIA]
COM, CONTROLE = "Com skill", "Controle"
CINZA = "#8C8C8C"


def carregar():
    geral = pd.read_csv(DADOS / "resumo_execucoes.csv")
    assert geral["execucao_id"].is_unique
    participantes = geral.loc[
        geral["tipo_execucao"].eq("participante")
        & geral["status_inclusao"].eq("em_analise")
        & geral["status_baseline"].eq("aprovado")
    ].copy()
    participantes["Evidência"] = participantes["evidencia_uso_skill"].map(EVIDENCIAS)
    assert participantes["Evidência"].notna().all()
    participantes["Grupo"] = participantes["Evidência"].map(
        {SEM: CONTROLE, MENCAO: COM, DECLARADO: COM}
    )
    participantes["rótulo"] = participantes["branch"]
    referencia = geral.loc[
        geral["tipo_execucao"].eq("referencia") & geral["status_baseline"].eq("aprovado")
    ].assign(Evidência=REFERENCIA, Grupo=REFERENCIA, rótulo=lambda tabela: tabela["execucao_id"])
    assert referencia["execucao_id"].tolist() == ["REF-H11"]
    medidas = pd.concat([participantes, referencia], ignore_index=True)
    medidas["testes_antes_exclusao"] = (
        medidas["testes_coletados"] + medidas["testes_excluidos_pos_experimento"]
    )
    assert medidas["testes_antes_exclusao"].gt(0).all()
    medidas["testes_falhos_pct"] = (
        100 * medidas["testes_excluidos_pos_experimento"] / medidas["testes_antes_exclusao"]
    )
    medidas["Evidência"] = pd.Categorical(medidas["Evidência"], categories=GRUPOS, ordered=True)
    return geral, medidas.sort_values(["Evidência", "execucao_id"], ignore_index=True)


def caracterizar(participantes):
    perfis = pd.read_csv(DADOS / "caracterizacao_participantes.csv")
    tabela = participantes.merge(perfis, on=["execucao_id", "branch"], how="left", validate="one_to_one")
    assert tabela["status_caracterizacao"].eq("disponivel").all()
    return tabela


def nova_figura(altura, colunas=1, linhas=1, **opcoes):
    """Figura na largura de uma página, sóbria e sem título. A descrição fica no texto do notebook."""
    plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .7,
                         "xtick.major.width": .7, "ytick.major.size": 0, "hatch.linewidth": .5})
    return plt.subplots(linhas, colunas, figsize=(6.3, altura), **opcoes)


def salvar_figura(figura, nome):
    FIGURAS.mkdir(exist_ok=True)
    caminho = FIGURAS / f"{nome}.png"
    figura.savefig(caminho, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=.04)
    plt.close(figura)
    display(Image(filename=str(caminho), width=760))


def resumir(dados, colunas):
    """Média, desvio-padrão e mediana de cada coluna por grupo. `colunas` associa coluna a rótulo."""
    return (dados.groupby("Grupo")[list(colunas)].agg(["mean", "std", "median"]).stack(0, future_stack=True)
            .rename(columns={"mean": "Média", "std": "Desvio-padrão", "median": "Mediana"})
            .unstack("Grupo").swaplevel(axis=1)[[COM, CONTROLE]].loc[list(colunas)]
            .rename(index=colunas).rename_axis(index=None, columns=[None, None]))
