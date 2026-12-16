# Dados do piloto de instrumentação em exp2

O sorteio entre as nove execuções selecionou `exp2`, SHA `022db126d5d7cf0af06f0dca4bf71bc1ea4da062`. A execução foi feita em uma cópia isolada do commit. A suíte completa apresentou falhas no código original. O recorte `tests/test_connection.py -k test_init` passou na checagem de baseline do Cosmic Ray e foi usado pelas duas ferramentas para inspecionar o formato das saídas. Os dados deste diretório correspondem a esse piloto técnico.

O alvo da mutação foi o módulo `src/_connection.py`. O Coverage.py registrou ramos e linhas com `--branch --source=src` e o JSON foi filtrado para o mesmo módulo. A configuração declara Python 3.11.14, pytest 9.2.0, Coverage.py 7.18.0, Cosmic Ray 8.9.0 e timeout por tarefa de cinco segundos. Os [resultados da checagem das suítes completas](../../validacao_suites.md) estão em documento próprio.

## Importação no notebook

Os cinco CSVs têm cabeçalho, usam UTF-8 e armazenam percentuais na escala 0–100 com ponto decimal. Campos em branco representam informação indisponível ou inaplicável, de acordo com a coluna. A coluna `regiao` em branco identifica o arquivo inteiro quando `escopo` é `arquivo` e o grupo sem definição quando `escopo` é `classe` ou `funcao`.

| Arquivo | Unidade de cada linha |
| --- | --- |
| `cobertura_resumo.csv` | Arquivo, classe ou função. Preserva contagens de linhas e de ramos, percentuais por métrica e percentual combinado. |
| `cobertura_linhas.csv` | Linha de código de um escopo, com estado executada, ausente ou excluída. |
| `cobertura_ramos.csv` | Arco de um escopo, identificado pelas linhas de origem e destino, com estado executado ou ausente. Os destinos negativos do Coverage.py são preservados. |
| `mutacao_tarefas.csv` | Tarefa de mutação. Preserva o estado do executor, o desfecho do comando de teste e uma classificação para distinguir timeout, falhas do executor, pulados e pendentes. |
| `mutacao_alteracoes.csv` | Alteração feita por um operador, com arquivo, posição, definição, ocorrência e argumentos. A chave de junção com as tarefas é `execucao`, `sha` e `job_id`. |

Exemplo com Pandas, a partir da raiz do workspace.

```python
from pathlib import Path
import pandas as pd

pasta = Path("analise/dados_derivados/piloto_exp2")
tabelas = {
    arquivo.stem: pd.read_csv(arquivo, dtype={"sha": "string", "job_id": "string"})
    for arquivo in pasta.glob("*.csv")
}
cobertura = tabelas["cobertura_resumo"]
connection = cobertura.query("escopo == 'classe' and regiao == 'Connection'")
tarefas = tabelas["mutacao_tarefas"]
alteracoes = tabelas["mutacao_alteracoes"]
```

A classificação `eliminada_sem_timeout` indica estado `killed`, executor `normal` e saída diferente do marcador `timeout`. A classificação registra o desfecho do comando. Uma causa específica, como erro de asserção ou de importação introduzido pela mutação, deve ser investigada na saída original. Os níveis de cobertura por arquivo, classe e função têm sobreposição, por isso as contagens devem ser lidas no escopo escolhido.

Os formatos originais do piloto estão em `fontes/`, com hashes registrados em `entradas.json`. Para reconstruir os CSVs em um diretório novo, a partir da raiz do workspace:

```sh
.venv-analise/bin/python analise/scripts/preparar_medidas.py \
  --execucao exp2 \
  --sha 022db126d5d7cf0af06f0dca4bf71bc1ea4da062 \
  --coverage-json analise/dados_derivados/piloto_exp2/fontes/coverage.json \
  --cosmic-jsonl analise/dados_derivados/piloto_exp2/fontes/cosmic-ray.jsonl \
  --saida /tmp/cps820-medidas-reconstruidas
```
