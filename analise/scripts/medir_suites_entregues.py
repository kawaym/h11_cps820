#!/usr/bin/env python3
"""Mede as suítes como foram entregues, sem corrigir nem excluir testes e sem mutação.

Para cada sessão, junta os arquivos entregues (`experimentos/`) ao código base, roda o pytest uma única vez com cobertura de
ramos de `h11.Connection` e classifica cada teste pela leitura do código (AST). Grava em
`analise/dados_derivados/`:

    suites_entregues.csv   uma linha por sessão
    testes_entregues.csv   uma linha por função de teste

Os dois arquivos têm resultados por sessão e ficam fora do git. Uso, na raiz do repositório:

    uv run --no-project --python 3.11 --with pytest==9.2.0 --with coverage==7.18.0 \
        python analise/scripts/medir_suites_entregues.py
"""
import ast
import csv
from importlib.metadata import version
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "analise/dados_derivados"

# Commit entregue, no repositório de origem, e alvo do pytest. O alvo é explícito em exp1 e exp10 porque a descoberta
# padrão não encontra os arquivos dessas sessões.
ENTREGAS = {
    "exp1": ("41eaaef3c33717b268042a0f73488b9123ec77a4", "tests/teste.py"),
    "exp2": ("022db126d5d7cf0af06f0dca4bf71bc1ea4da062", "tests"),
    "exp4": ("99b662d13f6878a2f75b59b33030cbf1f77fddef", "tests"),
    "exp5": ("275eaca50beed6f85ece16c7be09245bdbdb7a6a", "tests"),
    "exp6": ("bce56fd8e5ccca5ee3fb1ce97fd7e233053fb1bd", "tests"),
    "exp7": ("3e35f1093a4e333e4e02ea602bdd355eea6f7295", "tests"),
    "exp8": ("8a459e24de9a7f025f180a7bb82fe61eb937c914", "tests"),
    "exp9": ("efba6e7ac5dcb54aa7ea1b3c57743f2eaaedee1e", "tests"),
    "exp10": ("015f3fc42b4f584b5ef4c0fb07cc28c50ee32ef0",
              "home/kaway/Mestrado/CPS820/h11_cps820/tests/test_connection.py"),
}

PACOTES = {"h11", "src", "_connection", "_events", "_state"}
METODOS = {"send", "send_with_data_passthrough", "receive_data", "next_event",
           "start_next_cycle", "send_failed"}
FUNCOES = {"_keep_alive", "_body_framing", "get_comma_header", "set_comma_header",
           "has_expect_100_continue", "normalize_and_validate"}
PROPRIEDADES = {"trailing_data", "states", "our_state", "their_state",
                "they_are_waiting_for_100_continue"}

# Caso que a regra abaixo não decide sozinha, resolvido pela leitura do teste.
REVISADOS = {
    # O `except Exception` captura o próprio `assert False`, e a asserção seguinte termina em
    # `or len(error_str) > 0`. O teste passa com ou sem a exceção esperada.
    ("exp6", "test_connection_fixed.py", "TestKeepAlive", "test_start_next_cycle_in_idle_raises"): "nada",
}


# --- O que cada teste verifica -------------------------------------------------------------

def captura_assercao(tratador):
    """`except` amplo que não relança: engole a falha de qualquer asserção dentro do `try`."""
    nomes = {n.id for n in ast.walk(tratador.type) if isinstance(n, ast.Name)} if tratador.type else set()
    amplo = tratador.type is None or nomes & {"Exception", "BaseException", "AssertionError"}
    return bool(amplo) and not any(isinstance(n, ast.Raise) for n in ast.walk(tratador))


def tautologia(expressao):
    if isinstance(expressao, ast.Constant):
        return bool(expressao.value)
    return (isinstance(expressao, ast.BoolOp) and isinstance(expressao.op, ast.Or)
            and any(map(tautologia, expressao.values)))


def so_existencia(expressao):
    """`hasattr`, `callable`, `is not None` e `isinstance(x, Connection)`."""
    if isinstance(expressao, ast.BoolOp):
        return all(map(so_existencia, expressao.values))
    if isinstance(expressao, ast.Call) and isinstance(expressao.func, ast.Name):
        return expressao.func.id in {"hasattr", "callable"} or (
            expressao.func.id == "isinstance" and ast.unparse(expressao.args[1]) == "Connection")
    return (isinstance(expressao, ast.Compare) and isinstance(expressao.ops[0], ast.IsNot)
            and ast.unparse(expressao.comparators[0]) == "None")


def verificacoes(no, anulada=False):
    """Gera 'excecao', 'valor' ou 'existencia' para cada verificação capaz de reprovar o teste."""
    if isinstance(no, ast.Try):
        engole = any(map(captura_assercao, no.handlers))
        for filho in no.body:
            if not (anulada or engole) and (
                isinstance(filho, ast.Assert) and ast.unparse(filho.test) == "False"
                or isinstance(filho, ast.Raise) and "AssertionError" in ast.unparse(filho)
            ):
                yield "excecao"  # try: chamada(); assert False / except ErroEsperado
            else:
                yield from verificacoes(filho, anulada or engole)
        for filho in [*no.handlers, *no.orelse, *no.finalbody]:
            yield from verificacoes(filho, anulada)
        return
    if isinstance(no, ast.Assert):
        if not anulada and not tautologia(no.test):
            yield "existencia" if so_existencia(no.test) else "valor"
        return
    if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute):
        nome = no.func.attr
        if nome in {"raises", "assertRaises", "assertRaisesRegex"}:
            yield "excecao"
        elif nome.startswith("assert") and not anulada:
            fraca = nome == "assertIsNotNone" or (nome == "assertTrue" and so_existencia(no.args[0]))
            yield "existencia" if fraca else "valor"
    for filho in ast.iter_child_nodes(no):
        yield from verificacoes(filho, anulada)


def chama_h11(funcao):
    nomes = {n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
             for n in ast.walk(funcao) if isinstance(n, ast.Call)}
    return bool(nomes & (METODOS | FUNCOES))


def classificar(funcao):
    """nada < existencia < objeto_novo < comportamento."""
    tipos = {tipo for filho in funcao.body for tipo in verificacoes(filho)}
    if not tipos:
        return "nada"
    if "excecao" in tipos or ("valor" in tipos and chama_h11(funcao)):
        return "comportamento"
    return "objeto_novo" if "valor" in tipos else "existencia"


def corpo_vazio(funcao):
    """O corpo só tem docstring, `pass` ou import: o teste não faz nada e sempre passa."""
    return all(isinstance(no, (ast.Pass, ast.Import, ast.ImportFrom))
               or (isinstance(no, ast.Expr) and isinstance(no.value, ast.Constant)) for no in funcao.body)


def membro_prometido(funcao):
    """Membro público citado no nome do teste e se o corpo de fato o chama ou acessa."""
    for membro in sorted(METODOS | PROPRIEDADES, key=len, reverse=True):
        if re.search(rf"(?:^|_){membro}(?:_|$)", funcao.name):
            alvos = ((n.func for n in ast.walk(funcao) if isinstance(n, ast.Call))
                     if membro in METODOS else ast.walk(funcao))
            usa = any(isinstance(n, ast.Attribute) and n.attr == membro for n in alvos)
            return membro, "sim" if usa else "não"
    return "NA", "NA"


def usa_h11(arvore):
    modulos = [n.module or "" for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)]
    modulos += [a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names]
    return any(m.split(".")[0] in PACOTES for m in modulos)


def testes_do_arquivo(arvore):
    """Como no Python, uma redefinição com o mesmo nome no mesmo escopo substitui a anterior."""
    encontrados = {}
    for no in arvore.body:
        membros = no.body if isinstance(no, ast.ClassDef) else [no]
        classe = no.name if isinstance(no, ast.ClassDef) else ""
        for funcao in membros:
            if isinstance(funcao, ast.FunctionDef) and funcao.name.startswith("test"):
                encontrados[classe, funcao.name] = funcao
    return encontrados


# --- Execução como entregue ----------------------------------------------------------------

def executar(pasta, alvo):
    """Roda a suíte uma vez. Devolve a saída, os casos do JUnit e os ramos de Connection."""
    (pasta / "h11").symlink_to("src")
    (pasta / "cobertura.ini").write_text("[run]\nbranch = true\nsource = src\n")
    ambiente = {"PATH": "/usr/bin:/bin", "HOME": str(pasta), "PYTHONPATH": str(pasta),
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1", "PYTHONDONTWRITEBYTECODE": "1",
                "COVERAGE_FILE": str(pasta / "cobertura.dat")}
    coverage = [sys.executable, "-m", "coverage"]
    processo = subprocess.run(
        [*coverage, "run", "--rcfile=cobertura.ini", "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "--tb=line", "-o", "junit_family=xunit1", "--junitxml=junit.xml", alvo],
        cwd=pasta, env=ambiente, capture_output=True, text=True, timeout=300)
    subprocess.run([*coverage, "json", "--rcfile=cobertura.ini", "-q", "-o", "cobertura.json"],
                   cwd=pasta, env=ambiente, capture_output=True)
    casos = {}
    if (pasta / "junit.xml").exists():
        for caso in ET.parse(pasta / "junit.xml").iter("testcase"):
            erro = caso.find("error")
            if erro is not None and erro.get("message") == "collection failure":
                continue  # o pytest parou antes de existir qualquer teste
            ultimo = caso.get("classname").rsplit(".", 1)[-1]
            classe = "" if ultimo == Path(caso.get("file")).stem else ultimo
            chave = Path(caso.get("file")).name, classe, caso.get("name").split("[")[0]
            filhos = {filho.tag for filho in caso}
            casos.setdefault(chave, []).append(
                "falhou" if filhos & {"failure", "error"} else "pulado" if "skipped" in filhos else "aprovado")
    ramos = 0
    if (pasta / "cobertura.json").exists():
        arquivos = json.loads((pasta / "cobertura.json").read_text())["files"]
        alvo_medido = next(v for k, v in arquivos.items() if k.endswith("_connection.py"))
        resumo = alvo_medido["classes"]["Connection"]["summary"]
        assert resumo["num_branches"] == 82
        ramos = resumo["covered_branches"]
    return processo.stdout + processo.stderr, casos, ramos


def medir(branch, sha, alvo):
    identificacao = {"execucao_id": f"E{int(branch[3:]):02d}", "branch": branch}
    with TemporaryDirectory(prefix=f"cps820-{branch}-") as temporaria:
        pasta = Path(temporaria)
        for nome in ("src", "tests"):
            shutil.copytree(RAIZ / nome, pasta / nome, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(RAIZ / "pyproject.toml", pasta)
        shutil.copytree(RAIZ / "experimentos" / branch, pasta, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))
        arquivos = [pasta / alvo] if alvo.endswith(".py") else sorted((pasta / alvo).glob("test_*.py"))
        arvores = {arquivo: ast.parse(arquivo.read_text()) for arquivo in arquivos}
        saida, casos, ramos = executar(pasta, alvo)
        testes = []
        for arquivo, arvore in arvores.items():
            for (classe, nome), funcao in testes_do_arquivo(arvore).items():
                obtidos = casos.get((arquivo.name, classe, nome), ["não executou"])
                resultado = next((r for r in ("falhou", "não executou", "pulado") if r in obtidos), "aprovado")
                membro, usa = membro_prometido(funcao)
                testes.append({
                    **identificacao, "arquivo": str(arquivo.relative_to(pasta)), "classe": classe or "NA",
                    "teste": nome, "linha": funcao.lineno, "resultado": resultado,
                    "verifica": REVISADOS.get((branch, arquivo.name, classe, nome)) or classificar(funcao),
                    "corpo_vazio": "sim" if corpo_vazio(funcao) else "não",
                    "usa_h11": "sim" if usa_h11(arvore) else "não",
                    "membro_no_nome": membro, "usa_membro_do_nome": usa,
                })
    planos = [r for lista in casos.values() for r in lista]
    situacao = ("executou" if planos else "não iniciou" if "SyntaxError" in saida else "erro de coleta")
    uteis = [t for t in testes if t["resultado"] == "aprovado" and t["verifica"] == "comportamento"]
    return {
        **identificacao, "sha_entrega": sha, "alvo_pytest": alvo, "situacao": situacao,
        "funcoes_de_teste": len(testes), "casos_coletados": len(planos),
        "casos_aprovados": planos.count("aprovado"), "casos_falhos": planos.count("falhou"),
        "testes_aprovados_com_comportamento": len(uteis), "ramos_cobertos": ramos, "ramos_totais": 82,
        "versao_python": platform.python_version(), "versao_pytest": version("pytest"),
        "versao_coverage": version("coverage"),
    }, testes


def gravar(nome, linhas):
    SAIDA.mkdir(parents=True, exist_ok=True)
    with (SAIDA / nome).open("w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(linhas)


def main():
    suites, testes = [], []
    for branch, (sha, alvo) in ENTREGAS.items():
        suite, da_sessao = medir(branch, sha, alvo)
        suites.append(suite)
        testes.extend(da_sessao)
        print(f"{branch:6s} {suite['situacao']:15s} {suite['casos_aprovados']:3d} aprovados  "
              f"{suite['casos_falhos']:3d} falhos  {suite['ramos_cobertos']:2d}/82 ramos  "
              f"{suite['testes_aprovados_com_comportamento']:2d} testes úteis")
    gravar("suites_entregues.csv", suites)
    gravar("testes_entregues.csv", testes)


if __name__ == "__main__":
    main()
