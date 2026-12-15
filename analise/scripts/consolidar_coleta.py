#!/usr/bin/env python3
"""Consolida a coleta final sem misturar resultados da classe e do módulo."""

import argparse
import ast
from collections import Counter
import csv
import json
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory

from coletar_medidas import DERIVADOS, RAIZ, REFERENCIA
from preparar_medidas import METRICAS_COBERTURA, exportar_csv, regioes_cobertura, resultado_tarefa


CHAVE = ("medicao_id", "execucao_id", "sha_codigo")
REGIAO = (*CHAVE, "arquivo", "escopo", "regiao", "linha_inicial")
MUTACAO = (*CHAVE, "job_id")
CSV_GERAL = DERIVADOS / "resumo_execucoes.csv"
COLUNAS = {
    "cobertura_resumo.csv": (*REGIAO, *METRICAS_COBERTURA),
    "cobertura_linhas.csv": (*REGIAO, "linha", "estado"),
    "cobertura_ramos.csv": (*REGIAO, "origem", "destino", "estado"),
    "mutacao_tarefas.csv": (
        *MUTACAO, "escopo_mutacao", "resultado_registrado", "estado_worker", "desfecho_teste",
        "classificacao", "pytest_codigo", "pytest_coletados", "pytest_aprovados", "pytest_falhas",
        "pytest_pulados", "pytest_erros_coleta", "pytest_erros_setup_teardown", "fonte_resultado",
    ),
    "mutacao_alteracoes.csv": (
        *MUTACAO, "ordem_alteracao", "arquivo", "operador", "ocorrencia", "definicao",
        "linha_inicio", "coluna_inicio", "linha_fim", "coluna_fim", "argumentos_json",
    ),
}
CATEGORIAS = {
    "morto_elegivel": "mutantes_mortos_elegiveis", "sobreviveu": "mutantes_sobreviventes",
    "timeout": "mutantes_timeout", "incompetente": "mutantes_incompetentes",
    "erro_executor": "mutantes_erros_executor", "erro_coleta_ou_comando": "mutantes_erros_coleta_ou_comando",
    "pulada": "mutantes_pulados", "sem_teste": "mutantes_sem_teste",
    "pendente": "mutantes_pendentes", "indeterminada": "mutantes_indeterminados",
}


def carregar_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def extrair_cobertura(fonte, alvo, chave, tabelas):
    report = carregar_json(fonte / "coverage.json")
    if not report["meta"]["branch_coverage"]:
        raise ValueError(f"Cobertura de ramos ausente em {fonte}")
    arquivo = report["files"][alvo]
    for info, dados in regioes_cobertura({"files": {alvo: arquivo}}):
        regiao = (*chave, *info)
        summary = dados["summary"]
        tabelas["cobertura_resumo.csv"].append((*regiao, *(summary.get(campo) for campo in METRICAS_COBERTURA)))
        for campo, estado in (
            ("executed_lines", "executada"), ("missing_lines", "ausente"), ("excluded_lines", "excluida"),
        ):
            tabelas["cobertura_linhas.csv"].extend((*regiao, linha, estado) for linha in dados.get(campo, ()))
        for campo, estado in (("executed_branches", "executado"), ("missing_branches", "ausente")):
            tabelas["cobertura_ramos.csv"].extend((*regiao, inicio, fim, estado) for inicio, fim in dados.get(campo, ()))
    return arquivo["classes"]["Connection"]["summary"]


def intervalo_classe(fonte, alvo):
    with tarfile.open(fonte / "snapshot.tar.gz") as snapshot:
        arvore = ast.parse(snapshot.extractfile(alvo).read())
    classe = next(no for no in arvore.body if isinstance(no, ast.ClassDef) and no.name == "Connection")
    return classe.lineno, classe.end_lineno


def classificar(resultado, coletados_baseline):
    registrado, worker, desfecho, classe = resultado_tarefa(resultado)
    registro = {}
    if classe in {"eliminada_sem_timeout", "sobreviveu"} and worker == "normal":
        for linha in reversed((resultado.get("output") or "").splitlines()):
            if linha.startswith("CPS820_PYTEST="):
                registro = json.loads(linha.split("=", 1)[1])
                break
        if not registro:
            classe = "indeterminada"
        elif (registro["erros_coleta"] or registro["erros_setup_teardown"]
              or registro["coletados"] != coletados_baseline or registro["codigo"] not in (0, 1)):
            classe = "erro_coleta_ou_comando"
        elif desfecho == "killed" and registro["codigo"] == 1 and registro["falhas"]:
            classe = "morto_elegivel"
        elif desfecho == "survived" and registro["codigo"] == 0 and registro["aprovados"]:
            classe = "sobreviveu"
        else:
            classe = "indeterminada"
    elif classe not in CATEGORIAS:
        classe = "indeterminada"
    return registrado, worker, desfecho, classe, registro


def extrair_mutacao(fonte, alvo, chave, tabelas, baseline):
    primeira_linha, ultima_linha = intervalo_classe(fonte, alvo)
    estados = Counter()
    caminhos = fonte / "cosmic-ray.jsonl"
    with caminhos.open(encoding="utf-8") as dump:
        for numero, registro in enumerate(dump, start=1):
            tarefa, resultado = json.loads(registro)
            if not tarefa["mutations"]:
                raise ValueError(f"Tarefa sem alteração em {caminhos}:{numero}")
            dentro_classe = [
                mutacao["module_path"] == alvo
                and primeira_linha <= mutacao["start_pos"][0] <= mutacao["end_pos"][0] <= ultima_linha
                for mutacao in tarefa["mutations"]
            ]
            escopo = "classe" if all(dentro_classe) else "misto" if any(dentro_classe) else "modulo_fora_da_classe"
            chave_tarefa = (*chave, tarefa["job_id"])
            registrado, worker, desfecho, classe, pytest = classificar(resultado, baseline["coletados"])
            local = f"{caminhos.relative_to(RAIZ)}#L{numero}"
            campos_pytest = ("codigo", "coletados", "aprovados", "falhas", "pulados", "erros_coleta", "erros_setup_teardown")
            tabelas["mutacao_tarefas.csv"].append((
                *chave_tarefa, escopo, registrado, worker, desfecho, classe,
                *(pytest.get(campo) for campo in campos_pytest), local,
            ))
            if escopo == "classe":
                estados[classe] += 1
            for ordem, mutacao in enumerate(tarefa["mutations"], start=1):
                tabelas["mutacao_alteracoes.csv"].append((
                    *chave_tarefa, ordem, mutacao["module_path"], mutacao["operator_name"],
                    mutacao["occurrence"], mutacao.get("definition_name"),
                    *mutacao["start_pos"], *mutacao["end_pos"],
                    json.dumps(mutacao.get("operator_args", {}), ensure_ascii=False),
                ))
    if not estados or estados["pendente"]:
        raise ValueError(f"Sessão incompleta ou sem mutantes da classe em {fonte}")
    return estados


def percentual(numerador, denominador):
    return 100 * numerador / denominador if denominador else "NA"


def completar(linha, fontes, tabelas):
    if linha["status_inclusao"] not in ("em_analise", "referencia"):
        linha["status_baseline"] = "nao_executado"
        return

    fonte = fontes / linha["branch"]
    meta = carregar_json(fonte / "metadados.json")
    if meta["medicao_id"] != linha["medicao_id"] or "fim_utc" not in meta:
        raise ValueError(f"Metadados incompletos em {fonte}")
    linha.update({campo: meta[campo] for campo in linha if campo in meta})
    chave = tuple(linha[campo] for campo in CHAVE)
    baseline = meta["baseline_pytest"]
    alvo = meta["arquivo_mutado"]
    cobertura = extrair_cobertura(fonte, alvo, chave, tabelas)
    estados = extrair_mutacao(fonte, alvo, chave, tabelas, baseline)
    mortos = estados["morto_elegivel"]
    denominador = mortos + estados["sobreviveu"]
    linha.update(
        status_baseline="aprovado", testes_coletados=baseline["coletados"],
        testes_aprovados=baseline["aprovados"], testes_falharam=baseline["falhas"],
        testes_pulados=baseline["pulados"], erros_coleta=baseline["erros_coleta"],
        linhas_executaveis=cobertura["num_statements"], linhas_cobertas=cobertura["covered_lines"],
        linhas_nao_cobertas=cobertura["missing_lines"], linhas_excluidas=cobertura["excluded_lines"],
        cobertura_linhas_pct=percentual(cobertura["covered_lines"], cobertura["num_statements"]),
        ramos_totais=cobertura["num_branches"], ramos_cobertos=cobertura["covered_branches"],
        ramos_nao_cobertos=cobertura["missing_branches"], ramos_parciais=cobertura["num_partial_branches"],
        cobertura_ramos_pct=percentual(cobertura["covered_branches"], cobertura["num_branches"]),
        cobertura_combinada_pct=cobertura["percent_covered"], mutantes_gerados=sum(estados.values()),
        mutantes_no_denominador=denominador, escore_mutacao_pct=percentual(mortos, denominador),
        **{coluna: estados[estado] for estado, coluna in CATEGORIAS.items()},
    )
    motivos = []
    if linha["tipo_execucao"] == "referencia":
        motivos.append("Condição experimental e evidência de uso da skill inaplicáveis à referência")
    elif linha["condicao_skill_atribuida"] in ("", "NA"):
        motivos.append("Condição atribuída sem registro de alocação")
    if not cobertura["num_branches"]:
        motivos.append("Sem ramos no escopo")
    if not denominador:
        motivos.append("Sem mutantes elegíveis no denominador")
    linha["motivo_dado_ausente"] = ". ".join(motivos) or "nenhum"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fontes", required=True, type=Path)
    args = parser.parse_args()
    fontes = args.fontes.resolve()
    tabelas = {nome: [] for nome in COLUNAS}
    with CSV_GERAL.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        campos, linhas = leitor.fieldnames, list(leitor)
    if (fontes / REFERENCIA["branch"]).is_dir() and all(
        linha["medicao_id"] != REFERENCIA["medicao_id"] for linha in linhas
    ):
        linhas.append(dict.fromkeys(campos, "") | REFERENCIA)
    for linha in linhas:
        completar(linha, fontes, tabelas)
        for campo, valor in linha.items():
            if valor == "":
                linha[campo] = "NA"

    with TemporaryDirectory(dir=fontes.parent, prefix=".consolidacao-") as temporario:
        destino = Path(temporario)
        for nome, colunas in COLUNAS.items():
            exportar_csv(destino / nome, colunas, tabelas[nome])
        resumo = destino / CSV_GERAL.name
        with resumo.open("w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, campos, lineterminator="\n")
            escritor.writeheader()
            escritor.writerows(linhas)
        for nome in COLUNAS:
            (destino / nome).replace(fontes.parent / nome)
        resumo.replace(CSV_GERAL)
    print(f"{len(linhas)} linhas em {CSV_GERAL} e {len(tabelas)} tabelas detalhadas em {fontes.parent}")


if __name__ == "__main__":
    main()
