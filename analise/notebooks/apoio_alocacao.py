"""Dados e convenções dos notebooks 10 a 12, que usam a alocação confirmada pela equipe."""
import pandas as pd

from apoio_visualizacoes import DADOS

COM, CONTROLE = "Com skill", "Controle"
CORES_GRUPO = {COM: "#B85A1E", CONTROLE: "#2F6DA8"}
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


def carregar_sessoes(com_excluidas=False):
    """Uma linha por sessão em análise: alocação, processo, medidas das suítes e questionário em níveis.

    `com_excluidas=True` inclui o exp3, só para medir o efeito da exclusão. O questionário dele fica
    vazio: a equipe informou que não houve resposta, embora o CSV traga uma.
    """
    sessoes = pd.read_csv(DADOS / "alocacao.csv")
    for nome in ("processo_sessoes", "suites_entregues", "caracterizacao_participantes"):
        sessoes = sessoes.merge(pd.read_csv(DADOS / f"{nome}.csv"), on=["execucao_id", "branch"],
                                how="left", validate="one_to_one")
    assert len(sessoes) == 10 and sessoes["sha_entrega"].notna().all()
    sessoes["grupo"] = sessoes["condicao_alocada"].map({"com skill": COM, "controle": CONTROLE})
    sessoes["ramos_entregue"] = sessoes.pop("ramos_cobertos")

    # Medida do branch de análise, após correções e exclusões. O exp3 ficou sem nenhum teste
    # aproveitável (20 de 20 inválidos) e por isso entra com zero ramos.
    corrigidas = pd.read_csv(DADOS / "resumo_execucoes.csv").set_index("execucao_id")["ramos_cobertos"]
    sessoes["ramos_corrigida"] = sessoes["execucao_id"].map(corrigidas)
    assert sessoes.loc[sessoes["ramos_corrigida"].isna(), "branch"].tolist() == ["exp3"]
    sessoes["ramos_corrigida"] = sessoes["ramos_corrigida"].fillna(0).astype(int)

    for coluna, (_, escala) in ESCALAS.items():
        sessoes[coluna] = sessoes[coluna].map(escala.index)
    sessoes = sessoes.set_index("branch", drop=False)
    em_analise = sessoes["na_analise"].eq("sim")
    if com_excluidas:
        return sessoes.assign(**{coluna: sessoes[coluna].where(em_analise) for coluna in ESCALAS})
    return sessoes.loc[em_analise].copy()


def pontos(ramos):
    """Número de ramos em porcentagem dos 82 de h11.Connection."""
    return 100 * ramos / RAMOS


def numero(valor, casas=1, sinal=False):
    """Número no formato brasileiro, com o sinal de menos tipográfico."""
    return f"{valor:{'+' if sinal else ''}.{casas}f}".replace(".", ",").replace("-", "−")
