#!/usr/bin/env python3
"""Renderiza o fluxo da classe Connection a partir da AST do h11 local."""

import ast
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import textwrap


RAIZ = Path(__file__).resolve().parents[2]
CODIGO = RAIZ / "src/_connection.py"
DESTINO = RAIZ / "analise/notebooks/figuras/gfc_connection"
PAINEIS = (
    ("01", "inicializacao", "Inicialização", ("__init__",)),
    ("02", "propriedades", "Propriedades", (
        "states", "our_state", "their_state", "they_are_waiting_for_100_continue", "trailing_data",
    )),
    ("03", "buffer_e_leitor", "Buffer e leitor", ("receive_data", "_extract_next_receive_event")),
    ("04", "next_event", "Recepção de um evento", ("next_event",)),
    ("05", "eventos", "Eventos e troca de protocolo", ("_process_event", "_server_switch_event")),
    ("06", "atualizacoes", "Atualizações após o processamento", ("_process_event",)),
    ("07", "estado_e_io", "Estado e objetos de entrada e saída", (
        "start_next_cycle", "_process_error", "_get_io_object", "_respond_to_state_changes",
    )),
    ("08", "envio", "Envio de um evento", ("send", "send_with_data_passthrough", "send_failed")),
    ("09", "cabecalhos", "Cabeçalhos de resposta", ("_clean_up_response_headers_for_sending",)),
)
LIMITE_PROCESS_EVENT = 288
ROTULOS_ARESTA = {
    "sim": ("#24705E", "solid"), "não": ("#8C521D", "solid"),
    "excecao": ("#A34149", "dashed"), "chamada": ("#315B9E", "solid"),
    "normal": ("#526475", "solid"),
}
ESTILO_NO = {
    "entrada": ("oval", "#DDF3F1", "#1F7A73"),
    "acao": ("box", "#F6F8FB", "#93A5BB"),
    "condicao": ("diamond", "#FFF0D3", "#BE8732"),
    "retorno": ("box", "#E8F3EC", "#5C956F"),
    "excecao": ("box", "#FCE8E9", "#B95B61"),
    "saida": ("oval", "#E9F5ED", "#5C956F"),
    "portal": ("box", "#ECF2FF", "#5880B8"),
}


def nome_svg(painel):
    numero, nome, _, _ = painel
    return f"{numero}_{nome}.svg"


def atributos(**valores):
    return "[" + ", ".join(f"{nome}={json.dumps(valor, ensure_ascii=False)}"
                           for nome, valor in valores.items()) + "]"


def cabecalho(titulo, orientacao="TB"):
    return [
        "digraph Connection {",
        "graph " + atributos(
            label=titulo, labelloc="t", labeljust="l", rankdir=orientacao, bgcolor="#FFFFFF",
            fontname="DejaVu Sans", fontsize="20", pad="0.23", nodesep="0.35", ranksep="0.43",
            newrank="true", compound="true", splines="polyline", outputorder="edgesfirst",
        ),
        "node " + atributos(fontname="DejaVu Sans Mono", fontsize="9.5", fontcolor="#203047"),
        "edge " + atributos(fontname="DejaVu Sans", fontsize="8.5", arrowsize="0.65"),
    ]


def referencias(arvores, metodos, propriedades):
    encontrados = set()
    for arvore in arvores:
        for no in ast.walk(arvore):
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute):
                attr = no.func
                if isinstance(attr.value, ast.Name) and attr.value.id == "self" and attr.attr in metodos:
                    encontrados.add(("chama", attr.attr))
            if isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name):
                if no.value.id == "self" and no.attr in propriedades:
                    encontrados.add(("lê", no.attr))
    return sorted(encontrados)


def linha_codigo(no):
    primeira = f"L{no.lineno}  "
    return textwrap.fill(" ".join(ast.unparse(no).split()), width=56,
                         initial_indent=primeira, subsequent_indent=" " * len(primeira),
                         break_long_words=False, break_on_hyphens=False)


def instrucoes_reais(instrucoes):
    if (instrucoes and isinstance(instrucoes[0], ast.Expr)
            and isinstance(instrucoes[0].value, ast.Constant) and isinstance(instrucoes[0].value.value, str)):
        instrucoes = instrucoes[1:]
    return [no for no in instrucoes if not (isinstance(no, ast.AnnAssign) and no.value is None)]


class Fluxo:
    def __init__(self, painel, metodo, alvos, propriedades, paineis):
        self.painel = painel
        self.metodo = metodo
        self.alvos = alvos
        self.propriedades = propriedades
        self.paineis = paineis
        self.nos = {}
        self.arestas = []
        self.referencias = set()

    def no(self, rotulo, tipo="acao", codigo=(), url=None):
        identificador = f"p{self.painel}_{self.metodo}_{len(self.nos)}"
        forma, fundo, cor = ESTILO_NO[tipo]
        refs = referencias(codigo, self.alvos, self.propriedades)
        if refs:
            rotulo += "\n" + "\n".join(f"↗ {verbo} {nome} · P{self.alvos[nome]}" for verbo, nome in refs)
            self.referencias.update((self.painel, self.alvos[nome], verbo, nome) for verbo, nome in refs)
            if tipo == "acao":
                forma, fundo, cor = ESTILO_NO["portal"]
            externos = {self.alvos[nome] for _, nome in refs if self.alvos[nome] != self.painel}
            if len(externos) == 1:
                url = nome_svg(self.paineis[externos.pop()])
        props = dict(label=rotulo, shape=forma, fillcolor=fundo, color=cor,
                     style="rounded,filled" if forma == "box" else "filled", margin="0.11,0.07")
        if url:
            props.update(URL=url, target="_self", tooltip=rotulo)
        self.nos[identificador] = atributos(**props)
        return identificador

    def seta(self, origem, destino, rotulo, tipo="normal"):
        if not rotulo:
            raise ValueError("Toda aresta precisa de um rótulo")
        cor, estilo = ROTULOS_ARESTA[tipo]
        props = atributos(label=rotulo, color=cor, fontcolor=cor, style=estilo)
        self.arestas.append((origem, destino, props))

    def excecao_de_chamada(self, origem, objetos, capturador):
        if capturador and any(isinstance(no, ast.Call) for objeto in objetos for no in ast.walk(objeto)):
            self.seta(origem, capturador, "se a chamada lançar", "excecao")

    def condicao(self, teste, sim, nao, capturador):
        if isinstance(teste, ast.BoolOp):
            if isinstance(teste.op, ast.And):
                for termo in reversed(teste.values):
                    sim = self.condicao(termo, sim, nao, capturador)
                return sim
            for termo in reversed(teste.values):
                nao = self.condicao(termo, sim, nao, capturador)
            return nao

        origem = self.no(linha_codigo(teste) + "?", "condicao", (teste,))
        self.seta(origem, sim, "sim", "sim")
        self.seta(origem, nao, "não", "não")
        self.excecao_de_chamada(origem, (teste,), capturador)
        return origem

    def retorno(self, instrucao, capturador):
        valor = instrucao.value
        if self.metodo == "they_are_waiting_for_100_continue" and isinstance(valor, ast.BoolOp):
            primeiro, segundo = valor.values
            falso = self.no(f"L{instrucao.lineno}  retorna False", "retorno")
            verdadeiro = self.no(linha_codigo(segundo).replace("  ", "  retorna ", 1),
                                 "retorno", (segundo,))
            self.seta(falso, self.saida, "retorna")
            self.seta(verdadeiro, self.saida, "retorna")
            return self.condicao(primeiro, verdadeiro, falso, capturador)
        origem = self.no(linha_codigo(instrucao), "retorno", (instrucao,))
        self.seta(origem, self.saida, "retorna")
        self.excecao_de_chamada(origem, (instrucao,), capturador)
        return origem

    def compilar(self, instrucoes, continua, capturador=None):
        blocos = []
        for no in instrucoes:
            if isinstance(no, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                if blocos and isinstance(blocos[-1], list):
                    blocos[-1].append(no)
                else:
                    blocos.append([no])
            else:
                blocos.append(no)

        for no in reversed(blocos):
            if isinstance(no, ast.If):
                sim = self.compilar(no.body, continua, capturador)
                nao = self.compilar(no.orelse, continua, capturador)
                continua = self.condicao(no.test, sim, nao, capturador)
                continue
            if isinstance(no, ast.Try):
                if len(no.handlers) != 1 or no.orelse or no.finalbody:
                    raise ValueError(f"O tratamento da linha {no.lineno} precisa ser revisado")
                handler = no.handlers[0]
                nome = ast.unparse(handler.type) if handler.type else "qualquer exceção"
                rotulo = f"L{handler.lineno}  except {nome}"
                if handler.name:
                    rotulo += f" as {handler.name}"
                inicio_handler = self.no(rotulo, "excecao")
                passo_handler = self.compilar(handler.body, continua, capturador)
                self.seta(inicio_handler, passo_handler, "trata")
                primeira_instrucao = self.compilar(no.body, continua, inicio_handler)
                continua = self.no(f"L{no.lineno}  try")
                self.seta(continua, primeira_instrucao, "inicia bloco")
                continue
            if isinstance(no, ast.Assert):
                falha = self.no(f"L{no.lineno}  AssertionError", "excecao")
                self.seta(falha, capturador or self.falha, "lança", "excecao")
                continua = self.condicao(no.test, continua, falha, capturador)
                continue
            if isinstance(no, ast.Raise):
                origem = self.no(linha_codigo(no), "excecao", (no,))
                self.seta(origem, capturador or self.falha,
                          "capturada" if capturador else "propaga", "excecao")
                continua = origem
                continue
            if isinstance(no, ast.Return):
                continua = self.retorno(no, capturador)
                continue

            if isinstance(no, ast.Expr) and isinstance(no.value, ast.Call):
                chamada = no.value.func
                origem = self.no(linha_codigo(no), codigo=(no,))
                if ast.unparse(chamada) == "exc._reraise_as_remote_protocol_error":
                    self.seta(origem, capturador or self.falha, "relança como RemoteProtocolError", "excecao")
                else:
                    self.seta(origem, continua, "retorno normal")
                    self.excecao_de_chamada(origem, (no,), capturador)
                    if ast.unparse(chamada) == "self._cstate.start_next_cycle":
                        self.seta(origem, self.falha, "LocalProtocolError", "excecao")
                continua = origem
                continue

            if not isinstance(no, list):
                raise ValueError(f"Instrução não modelada na linha {no.lineno}: {type(no).__name__}")
            origem = self.no("\n".join(linha_codigo(instrucao) for instrucao in no), codigo=no)
            self.seta(origem, continua, "prossegue")
            self.excecao_de_chamada(origem, no, capturador)
            continua = origem

        return continua

    def metodo_dot(self, metodo):
        corpo = instrucoes_reais(metodo.body)
        inicio, fim = metodo.lineno, metodo.end_lineno
        rotulo_inicio, url_inicio = f"Entrada · L{inicio}", None
        rotulo_saida, url_saida = "Saída normal", None
        if self.metodo == "_process_event":
            if self.painel == "05":
                corpo = [no for no in corpo if no.lineno < LIMITE_PROCESS_EVENT]
                fim = corpo[-1].end_lineno
                rotulo_saida = f"↗ Continua em P06 · L{LIMITE_PROCESS_EVENT}"
                url_saida = nome_svg(self.paineis["06"])
                self.referencias.add(("05", "06", "continua", f"L{LIMITE_PROCESS_EVENT}"))
            else:
                corpo = [no for no in corpo if no.lineno >= LIMITE_PROCESS_EVENT]
                inicio = LIMITE_PROCESS_EVENT
                rotulo_inicio = f"↗ De P05 · L{inicio}"
                url_inicio = nome_svg(self.paineis["05"])

        entrada = self.no(rotulo_inicio, "portal" if url_inicio else "entrada", url=url_inicio)
        self.saida = self.no(rotulo_saida, "portal" if url_saida else "saida", url=url_saida)
        self.falha = self.no("Saída por exceção", "excecao")
        inicio_corpo = self.compilar(corpo, self.saida)
        self.seta(entrada, inicio_corpo, "inicia" if not url_inicio else "continua")

        usados = {no for a, b, _ in self.arestas for no in (a, b)}
        grupo = f"cluster_p{self.painel}_{self.metodo}"
        resultado = [f"subgraph {grupo} {{", "graph " + atributos(
            label=f"{self.metodo} · L{inicio}–L{fim}", labelloc="t", labeljust="l",
            fontsize="13", color="#CAD6E3", fontcolor="#203047", style="rounded", margin="14",
        )]
        resultado += [f"{identificador} {props};" for identificador, props in self.nos.items()
                      if identificador in usados]
        resultado += [f"{origem} -> {destino} {props};" for origem, destino, props in self.arestas]
        return resultado + ["}"]


def renderizar(linhas, saida, formato="svg"):
    subprocess.run(["dot", f"-T{formato}", "-o", str(saida)],
                   input="\n".join(linhas) + "\n}\n", text=True, check=True)


def mapa(paineis, conexoes, destino):
    linhas = cabecalho("Connection · mapa dos painéis", "LR")
    for numero, painel in paineis.items():
        _, _, titulo, _ = painel
        props = atributos(label=f"P{numero}\n{titulo}", shape="box", fillcolor="#ECF2FF",
                          color="#5880B8", style="rounded,filled", margin="0.15,0.12",
                          URL=nome_svg(painel), target="_self", fontname="DejaVu Sans")
        linhas.append(f"m{numero} {props};")
    pares = defaultdict(list)
    for origem, alvo, verbo, nome in sorted(conexoes):
        if origem != alvo:
            pares[origem, alvo].append(f"{verbo} {nome}")
    for (origem, alvo), rotulos in pares.items():
        cor = "#24705E" if (origem, alvo) == ("05", "06") else "#315B9E"
        props = atributos(label="\n".join(rotulos), color=cor, fontcolor=cor)
        linhas.append(f"m{origem} -> m{alvo} {props};")
    renderizar(linhas, destino / "00_mapa.svg")
    renderizar(linhas, destino / "00_mapa.png", "png")
    return len(pares)


def main():
    arvore = ast.parse(CODIGO.read_text(encoding="utf-8"))
    classe = next(no for no in arvore.body if isinstance(no, ast.ClassDef) and no.name == "Connection")
    metodos = {
        no.name: no for no in classe.body if isinstance(no, ast.FunctionDef)
        and not any(isinstance(d, ast.Name) and d.id == "overload" for d in no.decorator_list)
    }
    propriedades = {no.name for no in metodos.values()
                    if any(isinstance(d, ast.Name) and d.id == "property" for d in no.decorator_list)}
    alvos = {metodo: numero for numero, _, _, lista in PAINEIS if numero != "06" for metodo in lista}
    if set(alvos) != set(metodos):
        raise ValueError("O conjunto de métodos de Connection mudou")
    paineis = {painel[0]: painel for painel in PAINEIS}
    DESTINO.mkdir(parents=True, exist_ok=True)
    conexoes = set()
    arestas = 0
    for painel in PAINEIS:
        numero, _, titulo, nomes = painel
        linhas = cabecalho(f"P{numero} · {titulo}")
        for nome in nomes:
            fluxo = Fluxo(numero, nome, alvos, propriedades, paineis)
            linhas += fluxo.metodo_dot(metodos[nome])
            conexoes |= fluxo.referencias
            arestas += len(fluxo.arestas)
        renderizar(linhas, DESTINO / nome_svg(painel))
    arestas_mapa = mapa(paineis, conexoes, DESTINO)
    print(f"{len(metodos)} métodos, {len(PAINEIS)} painéis, {arestas} arestas de fluxo e {arestas_mapa} no mapa")


if __name__ == "__main__":
    main()
