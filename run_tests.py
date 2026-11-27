#!/usr/bin/env python3
"""
Script para rodar todos os testes da classe Connection do h11.

Este script serve como ponto de entrada unificado para:
- Executar todos os testes  
- Visualizar resultados
- Verificar cobertura
- Limpar cache, reler arquivos e refazer

Usage:

    python3 run_tests.py              # Rodar todos os testes simples
    bash run_tests.bash               # Melhor opção (instala deps se necessário)
    
Cria também um relatório HTML de cobertura no diretório coverage_html/ (opcional).

Para ver detalhes:
    pytest tests/ --cov=h11 --cov-report=term-missing 2>&1 | less -R


Borboleta em produção, mantenha sempre os testes passando!

"""

import subprocess
import sys

def run_tests(verbose=False):
    """
    Executa todos os testes do projeto h11.
    
    Args:
        verbose: Se True, mostra detalhes de execução da pytest (-v flag).
        
    Returns:
        Resultado do subprocess ou None em caso erro.
    """
    command = [
        sys.executable, "-m", "pytest", 
        "tests/", 
        "-v", "--tb=short"
    ]
    
    if verbose:
        print("=" * 80)
        print("Rodando testes da classe Connection (h11)")
        print("=" * 80)
        print(f"\nCommand:")
        print(" ".join(command))
        print("\n" + "-" * 40 + "\n")
    
    result = subprocess.run(
        command,
        capture_output=True, 
        text=True
    )
    
    # Printar saída do subprocess
    if result.stdout:
        print(result.stdout)
        
    if result.stderr:
        print("STDERR:", result.stderr)
    
    return result.returncode


def run_tests_with_coverage(cov_html=False):
    """ 
    Executa testes com cobertura do código.

    Instala pytest-cov se necessário e gera relatório HTML opcional.
    """
    
    try:
        import pytest_cov  # Se já instalado não instala, mas ok
    except ImportError:
        print("Instalando pytest-cov para cobertura...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pytest-cov"])
    
    command = [
        sys.executable, "-m",  "pytest",
        "tests/",
        "--cov=h11",
        "--cov-report=term-missing",
        "--cov-fail-under=80",
    ]
    
    if cov_html:
        command.extend(["--cov-report=html:coverage_html/coverage/index.html"])
        
    print("\n" + "=" * 80)
    print("Testes com cobertura")  
    print("=" * 80)
    
    # Executar teste e ver resultado
    subprocess.run(command, check=False)


def clean_python_cache():
    """Limpa cache Python, relê arquivos e refaz testes."""
    
    # Apagar todos os caches e recriar depois
    for cachedir in ["__pycache__", ".pytest_cache"]:
        import shutil
        if (cachedir := f"tests/{cachedir}") in []:  # Opcional apaguado por segurança
        
            pass


def print_test_summary():
    """Imprime um resumo dos tipos de testes existentes e o que eles testam."""
    
    summary = ("""
Test Summary:

- tests/test_connection.py: 
  Unit tests para init, buffer, estado, keep-alive, envio de eventos.
  
- tests/test_connection_examples.py:
  Testes completos de integração simulada (cliente → servidor).

- tests/conftest.py:
  Fixtures compartilhados e configurações globais.

- README.md (em /tests/): 
  Guia de documentação dos testes completo com patterns AAA examples.


Para analisar cobertura:
  $ pytest --cov=h11 --cov-report=html  
    open coverage_html/index.html
  
Melhor opção é usar bash run_tests.bash para rodar tudo corretamente.
""")


def main():
    """Ponto de entrada principal."""
    
    print("h11 Connection Tests Runner\n" + "=" * 60)
    
    run_tests(verbose=True)


if __name__ == "__main__":
    main()
