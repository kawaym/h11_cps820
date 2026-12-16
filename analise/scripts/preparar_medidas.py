#!/usr/bin/env python3
"""Converte Coverage.py JSON e Cosmic Ray JSON Lines em tabelas para notebook."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

METRICAS_COBERTURA = (
    "num_statements", "covered_lines", "missing_lines", "excluded_lines",
    "percent_statements_covered", "num_branches", "covered_branches",
    "missing_branches", "num_partial_branches", "percent_branches_covered",
    "percent_covered",
)
IDS = ("execucao", "sha")
REGIAO = (*IDS, "arquivo", "escopo", "regiao", "linha_inicial")


def exportar_csv(path, colunas, linhas):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(colunas)
        writer.writerows(linhas)


def regioes_cobertura(report):
    for arquivo, dados in report["files"].items():
        yield (arquivo, "arquivo", "", None), dados
        for campo, escopo in (("classes", "classe"), ("functions", "funcao")):
            for nome, regiao in dados.get(campo, {}).items():
                yield (arquivo, escopo, nome, regiao.get("start_line")), regiao


def tabelas_cobertura(report, origem, destino):
    resumo, linhas, ramos = [], [], []
    for identificador, regiao in regioes_cobertura(report):
        chave = (*origem, *identificador)
        summary = regiao["summary"]
        resumo.append((*chave, *(summary.get(campo) for campo in METRICAS_COBERTURA)))
        for campo, estado in (
            ("executed_lines", "executada"), ("missing_lines", "ausente"),
            ("excluded_lines", "excluida"),
        ):
            linhas.extend((*chave, linha, estado) for linha in regiao.get(campo, ()))
        for campo, estado in (("executed_branches", "executado"), ("missing_branches", "ausente")):
            ramos.extend((*chave, inicio, fim, estado) for inicio, fim in regiao.get(campo, ()))

    exportar_csv(destino / "cobertura_resumo.csv", (*REGIAO, *METRICAS_COBERTURA), resumo)
    exportar_csv(destino / "cobertura_linhas.csv", (*REGIAO, "linha", "estado"), linhas)
    exportar_csv(destino / "cobertura_ramos.csv", (*REGIAO, "origem", "destino", "estado"), ramos)


def resultado_tarefa(resultado):
    if resultado is None:
        return 0, None, None, "pendente"

    worker = resultado["worker_outcome"]
    teste = resultado["test_outcome"]
    if worker == "normal" and teste == "killed":
        classe = "timeout" if resultado.get("output") == "timeout" else "eliminada_sem_timeout"
    else:
        por_worker = {
            "exception": "erro_executor", "abnormal": "erro_executor",
            "skipped": "pulada", "no-test": "sem_teste",
        }
        por_teste = {"survived": "sobreviveu", "incompetent": "incompetente"}
        classe = por_worker.get(worker, por_teste.get(teste, "indeterminada"))
    return 1, worker, teste, classe


def tabelas_mutacao(dump, origem, destino):
    tarefas, alteracoes = [], []
    for linha in dump:
        if not linha.strip():
            continue
        tarefa, resultado = json.loads(linha)
        chave = (*origem, tarefa["job_id"])
        tarefas.append((*chave, *resultado_tarefa(resultado)))
        for ordem, mutacao in enumerate(tarefa["mutations"], start=1):
            alteracoes.append((
                *chave, ordem, mutacao["module_path"], mutacao["operator_name"],
                mutacao["occurrence"], mutacao.get("definition_name"),
                *mutacao["start_pos"], *mutacao["end_pos"],
                json.dumps(mutacao.get("operator_args", {}), ensure_ascii=False),
            ))

    exportar_csv(
        destino / "mutacao_tarefas.csv",
        (*IDS, "job_id", "resultado_registrado", "estado_worker", "desfecho_teste", "classificacao"),
        tarefas,
    )
    exportar_csv(
        destino / "mutacao_alteracoes.csv",
        (*IDS, "job_id", "ordem_alteracao", "arquivo", "operador", "ocorrencia",
         "definicao", "linha_inicio", "coluna_inicio", "linha_fim", "coluna_fim", "argumentos_json"),
        alteracoes,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execucao", required=True)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--coverage-json", required=True, type=Path)
    parser.add_argument("--cosmic-jsonl", required=True, type=Path)
    parser.add_argument("--saida", required=True, type=Path, help="diretório novo")
    args = parser.parse_args()

    bytes_coverage = args.coverage_json.read_bytes()
    report_coverage = json.loads(bytes_coverage)
    bytes_cosmic = args.cosmic_jsonl.read_bytes()
    origem = (args.execucao, args.sha)
    metadados = {
        "execucao": args.execucao,
        "sha": args.sha,
        "coverage_meta": report_coverage["meta"],
        "coverage_json_sha256": sha256(bytes_coverage).hexdigest(),
        "cosmic_jsonl_sha256": sha256(bytes_cosmic).hexdigest(),
    }
    if args.saida.exists():
        parser.error(f"o diretório de saída já existe: {args.saida}")
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.saida.parent) as temporario:
        destino = Path(temporario) / "tabelas"
        destino.mkdir()
        tabelas_cobertura(report_coverage, origem, destino)
        tabelas_mutacao(bytes_cosmic.decode("utf-8").splitlines(), origem, destino)
        (destino / "entradas.json").write_text(
            json.dumps(metadados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
        )
        destino.rename(args.saida)


if __name__ == "__main__":
    main()
