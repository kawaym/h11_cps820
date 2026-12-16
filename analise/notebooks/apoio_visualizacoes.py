"""Dados e convenções compartilhados pelos notebooks."""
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
        {SEM: "Sem skill", MENCAO: "Com skill", DECLARADO: "Com skill"}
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


def paineis_por_grupo(dados, grupos, metricas, nome, escala=None):
    """Quatro métricas por grupo, com média e mediana. `escala` fixa os eixos quando `dados` é um recorte."""
    escala = dados if escala is None else escala
    fig, eixos = nova_figura(6, 2, 2, sharey=True)
    fig.subplots_adjust(wspace=.1, hspace=.3)
    contagens = dados["grupo"].value_counts()
    for eixo, (campo, metrica, percentual) in zip(eixos.flat, metricas, strict=True):
        maximo = 100 if campo in ("cobertura_ramos_pct", "escore_mutacao_pct") else float(escala[campo].max())
        for posicao, (grupo, _) in enumerate(grupos):
            serie = dados.loc[dados["grupo"].eq(grupo)].sort_values("execucao_id")
            n = len(serie)
            if n > 1:
                eixo.vlines(serie[campo].median(), posicao - .34, posicao + .34, color=CINZA, linewidth=1.2, zorder=1)
                eixo.scatter(serie[campo].mean(), posicao + .4, s=20, marker="s", facecolor="white",
                             edgecolor="black", linewidth=.8, zorder=4)
            for indice, (rotulo, valor) in enumerate(zip(serie["rotulo"], serie[campo], strict=True)):
                y = posicao if n == 1 else posicao - .3 + .56 * indice / (n - 1)
                eixo.scatter(valor, y, s=16, color="black", marker="D" if grupo == "referencia" else "o", zorder=3)
                borda = valor > .8 * maximo
                eixo.annotate(rotulo, (valor, y), xytext=(-4 if borda else 4, 0), textcoords="offset points",
                              fontsize=7.5, ha="right" if borda else "left", va="center",
                              zorder=5)
        for divisoria in range(len(grupos) - 1):
            eixo.axhline(divisoria + .5, color=CINZA, linewidth=.4)
        eixo.set(xlim=(-.04 * maximo, 1.06 * maximo), ylim=(len(grupos) - .5, -.5),
                 xlabel=metrica + (" (%)" if percentual else ""))
        eixo.set_yticks(range(len(grupos)), [f"{rotulo} ({contagens.get(grupo, 0)})" for grupo, rotulo in grupos])
    salvar_figura(fig, nome)
