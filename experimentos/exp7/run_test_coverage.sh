#!/bin/bash
# Script para rodar testes com cobertura

echo "=========================================="
echo "Código de Cobertura dos Testes"
echo "=========================================="

set -e
cd /home/kaway/Mestrado/CPS820/h11_cps820

# Atualiza path Python e executa pytest com coverage
echo ""
echo "Rodando tests/test_connection* com cobertura..."
.venv/bin/python3 -m pytest \
  tests/test_connection.py \
  tests/test_connection_methods.py \
  tests/test_connection_complete.py \
  --cov=tests/ \
  --cov-report=term-missing \
  -v \
  2>&1 | head -80

echo ""
echo "=========================================="
echo "TOTAL: $(pytest tests/test_connection*.py -q)"
echo "=========================================="
