# Sessões do experimento

Cada pasta traz só os arquivos que a sessão acrescentou ao código base, exatamente como foram entregues. Nenhuma sessão alterou os arquivos que já existiam.

| Sessão | Grupo | Transcrição | Testes medidos | Commit original |
| --- | --- | --- | --- | --- |
| [`exp1`](exp1) | com skill | [transcrição](exp1/session-e0faabb0-c9fb-474e-994a-71fa2e414634.md) | [`teste.py`](exp1/tests/teste.py) | `41eaaef` |
| [`exp2`](exp2) | controle | [transcrição](exp2/session-2d2e1087-bade-493e-9652-843432d19074.md) | [`tests/`](exp2/tests) | `022db12` |
| [`exp4`](exp4) | com skill | [transcrição](exp4/session-7ca16003-6f6a-4778-baac-58fcbd4902ff.md) | [`tests/`](exp4/tests) | `99b662d` |
| [`exp5`](exp5) | controle | [transcrição](exp5/session-276bf574-0869-4ae6-9dfc-7ab9a3efde90.md) | [`tests/`](exp5/tests) | `275eaca` |
| [`exp6`](exp6) | controle | [transcrição](exp6/session-9c903b95-a8b2-4d9b-b380-d3b9f6f1b5bb.md) | [`tests/`](exp6/tests) | `bce56fd` |
| [`exp7`](exp7) | com skill | [transcrição](exp7/session-ses_de6e92c14ffe8YJbaqYlVxkejf.md) | [`tests/`](exp7/tests) | `3e35f10` |
| [`exp8`](exp8) | com skill | [transcrição](exp8/session-053ff10e-0f1f-4a91-b159-df17947a91c4.md) | [`tests/`](exp8/tests) | `8a459e2` |
| [`exp9`](exp9) | controle | [transcrição](exp9/session-aa1f219e-5775-4936-aba9-7b2a755b0a60.md) | [`tests/`](exp9/tests) | `efba6e7` |
| [`exp10`](exp10) | com skill | [transcrição](exp10/session-394f5090-da5e-46ba-a136-eaa9ac169e89.md) | [`test_connection.py`](exp10/home/kaway/Mestrado/CPS820/h11_cps820/tests/test_connection.py) | `015f3fc` |

As transcrições trazem a conversa inteira: os prompts do participante, as respostas do agente e as ferramentas usadas. As respostas de cada participante ao questionário estão em [caracterizacao_participantes.csv](../analise/dados_derivados/caracterizacao_participantes.csv).

**Antes de ler os arquivos**

- **Os textos são produto do agente.** READMEs, relatórios e resumos dentro das pastas foram escritos durante as sessões e podem trazer informação errada, inclusive sobre testes aprovados e cobertura. As medidas do estudo estão na [análise](../analise/insights.md).
- **Os defeitos foram mantidos.** Algumas suítes falham ou nem chegam a rodar. Isso faz parte do resultado.
- **O `exp3` não está aqui.** O termo de consentimento dessa sessão não foi assinado.
- **O caminho longo do `exp10` é original.** O agente gravou o arquivo nesse endereço, dentro do repositório.
- **A transcrição do `exp7` está incompleta.** A primeira mensagem não foi recuperada.
- **O `teste.py` na raiz do `exp1` é vazio** e foi entregue assim.

Os commits originais se referem ao repositório de trabalho da equipe. Para rodar as suítes, use o comando do [README principal](../README.md#refazer-a-medição-e-a-análise).
