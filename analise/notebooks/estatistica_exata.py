"""Comparações exatas para poucas sessões, usadas nos notebooks 10 a 12.

A sessão é a unidade: cada uma entra uma única vez em cada conta. Testes da mesma sessão não
são observações independentes, porque vêm da mesma pessoa, do mesmo agente e da mesma conversa.
Nenhuma função supõe distribuição. Todo valor-p é uma contagem sobre reorganizações dos
próprios dados observados.
"""
from itertools import combinations
from statistics import fmean as mean

import numpy as np
import pandas as pd

TOLERANCIA = 1e-6


def vitorias(a, b):
    """Em quantos pares (uma sessão de a, uma de b) a de a tem valor maior. Empate vale meio."""
    return sum((x > y) + 0.5 * (x == y) for x in a for y in b)


def comparar(a, b):
    """Compara dois grupos refazendo a conta em todas as divisões possíveis das mesmas sessões.

    `p` é bicaudal: a proporção das divisões com um placar de vitórias tão desequilibrado quanto
    o observado (teste de Mann–Whitney exato). `p_media` repete a conta com a diferença de médias.
    """
    a, b = list(a), list(b)
    valores, pares = a + b, len(a) * len(b)
    placar, diferenca = vitorias(a, b), mean(a) - mean(b)
    divisoes = extremas = extremas_media = 0
    for escolhidas in combinations(range(len(valores)), len(a)):
        x = [valores[i] for i in escolhidas]
        y = [valores[i] for i in range(len(valores)) if i not in escolhidas]
        divisoes += 1
        extremas += abs(vitorias(x, y) - pares / 2) >= abs(placar - pares / 2) - TOLERANCIA
        extremas_media += abs(mean(x) - mean(y)) >= abs(diferenca) - TOLERANCIA
    return {"n_a": len(a), "n_b": len(b), "media_a": mean(a), "media_b": mean(b),
            "diferenca": diferenca, "vitorias": placar, "pares": pares, "a12": placar / pares,
            "p": extremas / divisoes, "p_media": extremas_media / divisoes, "divisoes": divisoes}


def intervalo(a, b, erro=0.05):
    """Intervalo exato da diferença típica entre os grupos e sua confiança real.

    Ordena as diferenças de todos os pares e descarta nas pontas só o que o teste de vitórias
    rejeitaria. Como há poucas divisões possíveis, a confiança real fica um pouco acima de 1 - erro.
    """
    diferencas = sorted(x - y for x in a for y in b)
    minimo = len(a) * (len(a) - 1) / 2
    placares = [sum(posicoes) - minimo for posicoes in combinations(range(len(a) + len(b)), len(a))]
    cauda = lambda corte: sum(u <= corte for u in placares) / len(placares)
    corte = 0
    while 2 * cauda(corte) <= erro:
        corte += 1
    if corte == 0:
        return float("-inf"), float("inf"), 1.0
    return diferencas[corte - 1], diferencas[-corte], 1 - 2 * cauda(corte - 1)


def _postos(valores):
    postos = pd.Series(valores, dtype=float).rank().to_numpy()
    centrados = postos - postos.mean()
    return (centrados / np.sqrt((centrados ** 2).sum())).astype(np.float32)


def _permutacoes(n):
    ordens = np.zeros((1, 1), dtype=np.int8)
    for novo in range(1, n):
        ordens = np.concatenate([np.insert(ordens, i, novo, axis=1) for i in range(novo + 1)])
    return ordens


def associar(fatores, desfecho):
    """Correlação de Spearman de cada fator com o desfecho, com p exato e correção de Holm.

    O p compara o valor observado com todas as ordens possíveis do desfecho (10! = 3.628.800 para
    dez sessões). Para um fator sim/não, equivale ao teste de `comparar`.
    """
    y = _postos(desfecho)
    embaralhado = y[_permutacoes(len(y))]
    linhas = []
    for nome in fatores:
        x = _postos(fatores[nome])
        rho = float(x @ y)
        p = float((np.abs(embaralhado @ x) >= abs(rho) - 1e-5).mean())
        linhas.append({"fator": nome, "rho": rho, "p": p})
    tabela = pd.DataFrame(linhas).sort_values("p", ignore_index=True)
    restantes = len(tabela) - tabela.index.to_numpy()
    tabela["p_holm"] = (tabela["p"] * restantes).cummax().clip(upper=1)
    return tabela
