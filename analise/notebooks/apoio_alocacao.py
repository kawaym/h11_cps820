"""Dados e convenções dos notebooks 10 a 12, que usam a alocação confirmada pela equipe."""
from IPython.display import Image, display
import matplotlib.pyplot as plt
import pandas as pd

from apoio_visualizacoes import DADOS, FIGURAS

COM, CONTROLE = "Com skill", "Controle"
CINZA = "#8C8C8C"
RAMOS = 82

# Respostas do questionário em ordem crescente, como no formulário.
ESCALAS = {
    "tempo_programacao": ("Tempo de programação",
        ["Menos de 1 ano", "Entre 1 e 2 anos", "Entre 3 e 5 anos", "Mais de 5 anos"]),
    "uso_previo_pytest": ("Uso prévio de pytest",
        ["Nunca", "Conheço, mas nunca utilizei", "Utilizei ocasionalmente", "Utilizo frequentemente"]),
    "frequencia_agentes_ia_programacao": ("Frequência de uso de agentes",
        ["Raramente", "Algumas vezes por mês", "Algumas vezes por semana", "Diariamente"]),
    "cursou_disciplina_eng_software": ("Cursou Engenharia de Software", ["Não", "Sim"]),
    "uso_previo_skills_agenticas": ("Uso prévio de skills",
        ["Nunca ouvi falar", "Conheço o conceito, mas nunca utilizei", "Já utilizei algumas vezes",
         "Utilizo frequentemente"]),
    "experiencia_python": ("Experiência com Python", ["Básica", "Intermediária", "Avançada"]),
    "uso_agentes_para_gerar_testes": ("Uso de agentes para gerar testes",
        ["Nunca", "Uma ou duas vezes", "Ocasionalmente", "Frequentemente"]),
    "experiencia_testes_automatizados": ("Experiência com testes automatizados",
        ["Nenhuma experiência", "Básica", "Intermediária", "Avançada"]),
}


def carregar_sessoes():
    """Uma linha por sessão em análise: alocação, processo, medidas das suítes e questionário em níveis.

    Ficam fora as sessões com `na_analise` igual a "não" em alocacao.csv.
    """
    sessoes = pd.read_csv(DADOS / "alocacao.csv").query("na_analise == 'sim'")
    for nome in ("processo_sessoes", "suites_entregues", "caracterizacao_participantes"):
        sessoes = sessoes.merge(pd.read_csv(DADOS / f"{nome}.csv"), on=["execucao_id", "branch"],
                                how="left", validate="one_to_one")
    assert len(sessoes) == 9 and sessoes["sha_entrega"].notna().all()
    sessoes["grupo"] = sessoes["condicao_alocada"].map({"com skill": COM, "controle": CONTROLE})
    sessoes["ramos_entregue"] = sessoes.pop("ramos_cobertos")

    # Medida dos notebooks 01 a 09, após correções e exclusões.
    corrigidas = pd.read_csv(DADOS / "resumo_execucoes.csv").set_index("execucao_id")["ramos_cobertos"]
    sessoes["ramos_corrigida"] = sessoes["execucao_id"].map(corrigidas).astype(int)

    for coluna, (_, escala) in ESCALAS.items():
        sessoes[coluna] = sessoes[coluna].map(escala.index)
    return sessoes.set_index("branch", drop=False)


def pontos(ramos):
    """Número de ramos em porcentagem dos 82 de h11.Connection."""
    return 100 * ramos / RAMOS


def numero(valor, casas=1, sinal=False):
    """Número no formato brasileiro, com o sinal de menos tipográfico."""
    return f"{valor:{'+' if sinal else ''}.{casas}f}".replace(".", ",").replace("-", "−")


def nova_figura(altura, colunas=1, **opcoes):
    """Figura na largura de uma página, sóbria e sem título. A descrição fica no texto do notebook."""
    plt.rcParams.update({"font.family": "serif", "font.serif": ["STIXGeneral", "DejaVu Serif"], "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": .7,
                         "xtick.major.width": .7, "ytick.major.size": 0, "hatch.linewidth": .5})
    return plt.subplots(1, colunas, figsize=(6.3, altura), **opcoes)


def salvar_figura(figura, nome):
    caminho = FIGURAS / f"{nome}.png"
    figura.savefig(caminho, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=.04)
    plt.close(figura)
    display(Image(filename=str(caminho), width=760))
