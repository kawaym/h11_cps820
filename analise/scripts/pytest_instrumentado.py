#!/usr/bin/env python3
"""Executa pytest e registra um desfecho legível no log de cada mutante."""

import json
from pathlib import Path
import sys

import pytest


MARCADOR = "CPS820_PYTEST="


class ResultadoPytest:
    def __init__(self):
        self.contagens = dict(coletados=0, aprovados=0, falhas=0, pulados=0,
                              erros_coleta=0, erros_setup_teardown=0)

    def pytest_collection_finish(self, session):
        self.contagens["coletados"] = len(session.items)

    def pytest_collectreport(self, report):
        if report.failed:
            self.contagens["erros_coleta"] += 1

    def pytest_runtest_logreport(self, report):
        if report.skipped:
            self.contagens["pulados"] += 1
        elif report.when == "call":
            self.contagens["aprovados" if report.passed else "falhas"] += 1
        elif report.failed:
            self.contagens["erros_setup_teardown"] += 1


def main():
    sys.path.insert(0, str(Path.cwd()))
    resultado = ResultadoPytest()
    codigo = int(pytest.main(sys.argv[1:], plugins=[resultado]))
    print(MARCADOR + json.dumps({"codigo": codigo, **resultado.contagens}), flush=True)
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
