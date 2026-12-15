"""Dados e convenções compartilhados pelos notebooks 05 a 09."""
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
CORES = {SEM: "#376680", MENCAO: "#A45119", DECLARADO: "#087464", REFERENCIA: "#293345"}
TEXTO = "#202D3D"
SECUNDARIO = "#526478"
GRADE = "#DDE4EB"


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


def titulo(figura, texto, subtitulo, esquerda=0.085):
    figura.text(esquerda, 0.96, texto, fontsize=21, weight="bold", color=TEXTO, va="top")
    posicao_subtitulo = 0.96 - max(0.048, 0.36 / figura.get_figheight())
    figura.text(esquerda, posicao_subtitulo, subtitulo, fontsize=10.5, color=SECUNDARIO, va="top")


def estilo_eixo(eixo, grade="x"):
    eixo.set_axisbelow(True)
    eixo.grid(axis=grade, color=GRADE, linewidth=0.8)
    eixo.spines[["top", "right", "left", "bottom"]].set_visible(False)
    eixo.tick_params(length=0, pad=6, colors=SECUNDARIO, labelsize=9)
    eixo.xaxis.label.set_color(TEXTO)
    eixo.yaxis.label.set_color(TEXTO)


def salvar(figura, nome, largura=1100):
    FIGURAS.mkdir(exist_ok=True)
    caminho = FIGURAS / f"{nome}.png"
    figura.savefig(caminho, dpi=180, facecolor="white")
    plt.close(figura)
    display(Image(filename=str(caminho), width=largura))
