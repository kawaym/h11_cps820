#!/usr/bin/env python3
"""Congela as suítes e coleta Coverage.py e Cosmic Ray em cópias isoladas."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


RAIZ = Path(__file__).resolve().parents[2]
DERIVADOS = RAIZ / "analise/dados_derivados"
WORKTREES = RAIZ / "h11_cps820/branches"
ARQUIVO_ALVO = "src/_connection.py"
REFERENCIA = {
    "medicao_id": "REF-connection", "execucao_id": "REF-H11", "branch": "h11-original",
    "tipo_execucao": "referencia", "status_inclusao": "referencia", "escopo": "classe",
    "alvo": "h11.Connection", "testes_excluidos_pos_experimento": 0,
}
TEMPO_LIMITE = 5.0
ALVOS_PYTEST = {
    "exp1": "tests/teste.py",
    "exp10": "home/kaway/Mestrado/CPS820/h11_cps820/tests/test_connection.py",
}
RUNNER = Path(__file__).with_name("pytest_instrumentado.py")
ENV = {"PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
       "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONDONTWRITEBYTECODE": "1"}


def executar(comando, pasta, log, ambiente=ENV):
    with log.open("wb") as arquivo:
        resultado = subprocess.run(comando, cwd=pasta, env=ambiente,
                                   stdout=arquivo, stderr=subprocess.STDOUT)
    if resultado.returncode:
        raise RuntimeError(f"{comando[1:]} retornou {resultado.returncode}. Log: {log}")


def registro_pytest(log):
    for linha in reversed(log.read_text(errors="replace").splitlines()):
        if linha.startswith("CPS820_PYTEST="):
            return json.loads(linha.split("=", 1)[1])
    raise ValueError(f"Resultado do pytest ausente em {log}")


def hash_arquivos(raiz, caminhos):
    digest = hashlib.sha256()
    for caminho in sorted(caminhos):
        digest.update(caminho.encode() + b"\0")
        digest.update(hashlib.sha256((raiz / caminho).read_bytes()).digest())
    return digest.hexdigest()


def congelar(worktree, diretorio_codigo, destino, fonte, alvo):
    git = ["git", "-C", str(worktree)]
    caminhos_git = [diretorio_codigo, "pyproject.toml", alvo]
    if diretorio_codigo == "src":
        caminhos_git.append("tests")
    caminhos = subprocess.check_output(
        [*git, "ls-files", "-z", "--", *caminhos_git],
    ).decode().strip("\0").split("\0")
    sha = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    for caminho in caminhos:
        arquivo = destino / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(worktree / caminho, arquivo)

    with tarfile.open(fonte / "snapshot.tar.gz", "w:gz") as snapshot:
        for caminho in sorted(caminhos):
            snapshot.add(destino / caminho, arcname=caminho)
    producao = [caminho for caminho in caminhos if caminho.startswith(f"{diretorio_codigo}/")
                and not caminho.startswith(f"{diretorio_codigo}/tests/")]
    testes = set(caminhos).difference(producao)
    return sha, hash_arquivos(destino, testes), producao, hash_arquivos(destino, producao)


def coletar(linha, pasta_fontes):
    branch = linha["branch"]
    fonte = pasta_fontes / branch
    fonte.mkdir()
    referencia = linha["tipo_execucao"] == "referencia"
    worktree = RAIZ / "h11" if referencia else WORKTREES / branch
    diretorio_codigo = "h11" if referencia else "src"
    arquivo_alvo = "h11/_connection.py" if referencia else ARQUIVO_ALVO
    alvo = "h11/tests" if referencia else ALVOS_PYTEST.get(branch, "tests")
    with TemporaryDirectory(prefix=f"cps820-{branch}-") as temporario:
        pasta = Path(temporario)
        sha, hash_suite, producao, hash_producao = congelar(worktree, diretorio_codigo, pasta, fonte, alvo)
        if not referencia:
            (pasta / "h11").symlink_to("src", target_is_directory=True)
        shutil.copy2(RUNNER, pasta / RUNNER.name)
        argumentos_pytest = ["-q", "-ra", "-p", "no:cacheprovider", "--tb=short", alvo]
        comando_pytest = [sys.executable, RUNNER.name, *argumentos_pytest]
        config_coverage = fonte / "coverage.ini"
        texto_coverage = f"[run]\nbranch = true\nsource = {diretorio_codigo}\n"
        if referencia:
            texto_coverage += "omit = h11/tests/*\n"
        config_coverage.write_text(texto_coverage, encoding="utf-8")
        config_cosmic = fonte / "cosmic-ray.toml"
        config_cosmic.write_text(
            f'[cosmic-ray]\nmodule-path = "{arquivo_alvo}"\n'
            f'timeout = {TEMPO_LIMITE}\nexcluded-modules = []\n'
            f'test-command = {json.dumps(shlex.join(comando_pytest))}\n\n'
            '[cosmic-ray.distributor]\nname = "local"\n', encoding="utf-8",
        )
        metadados = {
            "medicao_id": linha["medicao_id"], "execucao_id": linha["execucao_id"], "branch": branch,
            "sha_codigo": sha, "hash_suite": hash_suite, "hash_producao": hash_producao,
            "config_id": "coleta_connection_v1", "alvo_pytest": alvo,
            "versao_python": platform.python_version(), "versao_pytest": version("pytest"),
            "versao_coverage": version("coverage"), "versao_cosmic_ray": version("cosmic-ray"),
            "timeout_mutacao_s": TEMPO_LIMITE,
            "inicio_utc": datetime.now(timezone.utc).isoformat(),
            "arquivo_mutado": arquivo_alvo,
        }
        caminho_metadados = fonte / "metadados.json"
        caminho_metadados.write_text(json.dumps(metadados, ensure_ascii=False, indent=2) + "\n")
        ambiente_coverage = {**ENV, "COVERAGE_FILE": str(fonte / ".coverage")}
        coverage = [sys.executable, "-m", "coverage"]
        executar([*coverage, "run", f"--rcfile={config_coverage}", RUNNER.name, *argumentos_pytest],
                 pasta, fonte / "coverage-run.log", ambiente_coverage)
        baseline = registro_pytest(fonte / "coverage-run.log")
        if baseline["codigo"] != 0 or baseline["aprovados"] == 0:
            raise ValueError(f"Baseline de cobertura inválida em {branch}: {baseline}")
        executar([*coverage, "json", f"--rcfile={config_coverage}", "-o", str(fonte / "coverage.json")],
                 pasta, fonte / "coverage-json.log", ambiente_coverage)
        cosmic = str(Path(sys.executable).parent / "cosmic-ray")
        executar([cosmic, "baseline", str(config_cosmic)], pasta, fonte / "cosmic-baseline.log")
        sessao = fonte / "cosmic-ray.sqlite"
        executar([cosmic, "init", str(config_cosmic), str(sessao)], pasta, fonte / "cosmic-init.log")
        metadados["baseline_pytest"] = baseline
        caminho_metadados.write_text(json.dumps(metadados, ensure_ascii=False, indent=2) + "\n")
        print(f"{branch}: cobertura salva, baseline aprovado, mutação iniciada", flush=True)
        executar([cosmic, "exec", str(config_cosmic), str(sessao)], pasta, fonte / "cosmic-exec.log")
        executar([cosmic, "dump", str(sessao)], pasta, fonte / "cosmic-ray.jsonl")
        if hash_arquivos(pasta, producao) != hash_producao:
            raise RuntimeError(f"O código da cópia de {branch} divergiu após a mutação")
        metadados["fim_utc"] = datetime.now(timezone.utc).isoformat()
        caminho_metadados.write_text(json.dumps(metadados, ensure_ascii=False, indent=2) + "\n")
        print(f"{branch}: coleta concluída", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fontes", required=True, type=Path)
    parser.add_argument("--processos", type=int, default=4)
    parser.add_argument("--referencia", action="store_true", help="coleta apenas a suíte original do clone h11")
    args = parser.parse_args()
    fontes = args.fontes.resolve()
    if args.referencia:
        linhas = [REFERENCIA]
    else:
        with (DERIVADOS / "resumo_execucoes.csv").open() as csv_geral:
            linhas = [linha for linha in csv.DictReader(csv_geral) if linha["status_inclusao"] == "em_analise"]
    fontes.mkdir(parents=True, exist_ok=args.referencia)
    runner_arquivado = fontes / RUNNER.name
    if runner_arquivado.is_file():
        if runner_arquivado.read_bytes() != RUNNER.read_bytes():
            raise ValueError(f"Runner divergente em {runner_arquivado}")
    else:
        shutil.copy2(RUNNER, runner_arquivado)
    erros = []
    with ThreadPoolExecutor(max_workers=args.processos) as pool:
        tarefas = {pool.submit(coletar, linha, fontes): linha["branch"] for linha in linhas}
        for tarefa in as_completed(tarefas):
            try:
                tarefa.result()
            except Exception as erro:
                erros.append(tarefas[tarefa])
                print(f"{tarefas[tarefa]}: {erro}", file=sys.stderr, flush=True)
    return int(bool(erros))


if __name__ == "__main__":
    raise SystemExit(main())
