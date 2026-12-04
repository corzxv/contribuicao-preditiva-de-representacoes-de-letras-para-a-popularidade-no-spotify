# Guia de reprodução

## Ambiente

A análise foi executada em Windows com Python 3.13. Na raiz do repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-cientificos.txt
.\.venv\Scripts\python.exe -m pip install -e . --no-deps
```

`requirements-cientificos.txt` fixa as versões usadas, incluindo `torch` e `sentence-transformers` para os embeddings. Os scripts são executados a partir da raiz, por exemplo `python scripts/57_classificar_amostra_9526.py`.

## Dados de entrada

Nenhum dado é versionado. As entradas ficam em `data/`, que o `.gitignore` exclui.

| Fonte | Origem | Local esperado |
| --- | --- | --- |
| Catálogo Spotify | [Kaggle: Spotify 1 Million Tracks](https://www.kaggle.com/datasets/amitanshjoshi/spotify-1million-tracks) | `data/raw/spotify/spotify_data.csv` |
| Letras | Dump público da [LRCLIB](https://lrclib.net/) de 12/10/2026, preparado pelo script 05 | Pasta em disco externo, informada em `--dest` (padrão `D:/TCC_LRCLIB`) |
| Modelo de embeddings | `intfloat/multilingual-e5-small`, revisão fixada, baixado pelo script 20 | Cache local do Hugging Face |

Os produtos intermediários com letras ou identificadores de faixas são gravados em `data/derived/` e nunca são publicados. Cada etapa grava em `reports/` um resumo com contagens, métricas e somas SHA-256 das entradas, que a etapa seguinte confere antes de rodar.

## Etapas

A numeração dos scripts segue a ordem cronológica do projeto. Os números ausentes correspondem a etapas exploratórias que não entraram na monografia e foram retirados do repositório.

### 1. Base local de letras e primeira coorte

A primeira coorte de 200 mil faixas construiu o índice local da LRCLIB e os vínculos que a amostra final reaproveita.

| Script | Etapa | Resultados | Protocolo |
| --- | --- | --- | --- |
| 05 | Download e extração verificada do dump LRCLIB | (dados locais) | |
| 11 | Auditoria do catálogo Spotify | [`auditoria_catalogo_spotify_20261031`](../reports/auditoria_catalogo_spotify_20261031/) | |
| 12 | Sorteio estratificado de 200 mil faixas | [`amostra_spotify_200k_20261031`](../reports/amostra_spotify_200k_20261031/) | [Plano amostral](plano_amostral_200k.md) |
| 13 | Busca local das letras | [`busca_local_200k_20261031`](../reports/busca_local_200k_20261031/) | [Busca local](protocolo_busca_local_200k.md) |
| 14 | Recuperação complementar | [`recuperacao_letras_200k_v2`](../reports/recuperacao_letras_200k_v2/) | [Recuperação](protocolo_recuperacao_letras_200k_v2.md) |
| 17 | Auditoria de prontidão dos dados | [`prontidao_dados_200k_v1`](../reports/prontidao_dados_200k_v1/) | |
| 20 | Embeddings multilíngues das letras | [`embeddings_multilingues_200k_v1`](../reports/embeddings_multilingues_200k_v1/) | [Embeddings](protocolo_embeddings_multilingues_200k_v1.md) |

### 2. Amostra final e vinculação das letras

| Script | Etapa | Resultados |
| --- | --- | --- |
| 39 | Descrição do catálogo completo e PCA exploratória | [`descritiva_catalogo_completo_v1`](../reports/descritiva_catalogo_completo_v1/) |
| 40 | Sorteio da nova amostra do catálogo | [`nova_amostra_catalogo_v1`](../reports/nova_amostra_catalogo_v1/) |
| 41 | Reaproveitamento dos vínculos da primeira coorte | [`reaproveitamento_nova_amostra_v1`](../reports/reaproveitamento_nova_amostra_v1/) |
| 42 | Busca local das faixas restantes | [`busca_local_nova_amostra_v1`](../reports/busca_local_nova_amostra_v1/) |
| 43 | Revisão de bloqueios por formatação e versões | [`revisao_matching_nova_amostra_v2`](../reports/revisao_matching_nova_amostra_v2/) |
| 44 | Diagnóstico das consultas sem candidato | [`diagnostico_chaves_nova_amostra_v1`](../reports/diagnostico_chaves_nova_amostra_v1/) |
| 45 | Consolidação dos dados observados | [`consolidacao_dados_nova_amostra_v1`](../reports/consolidacao_dados_nova_amostra_v1/) |
| 46 | Revisão de textos concorrentes após uniformizar a caixa | [`revisao_caixa_nova_amostra_v1`](../reports/revisao_caixa_nova_amostra_v1/), [`cobertura_pos_revisao_caixa_nova_amostra_v1`](../reports/cobertura_pos_revisao_caixa_nova_amostra_v1/) |
| 47 | Revisão entre letra simples e sincronizada | [`revisao_caixa_plain_lrc_nova_amostra_v1`](../reports/revisao_caixa_plain_lrc_nova_amostra_v1/), [`cobertura_pos_revisao_plain_lrc_nova_amostra_v1`](../reports/cobertura_pos_revisao_plain_lrc_nova_amostra_v1/) |
| 48 | Registro das variantes de grafia do artista | [`revisao_variantes_artista_nova_amostra_v1`](../reports/revisao_variantes_artista_nova_amostra_v1/), [`cobertura_pos_revisao_variantes_nova_amostra_v1`](../reports/cobertura_pos_revisao_variantes_nova_amostra_v1/) |
| 49 | Piloto de busca online na LRCLIB | [`piloto_online_nova_amostra_v1`](../reports/piloto_online_nova_amostra_v1/) |
| 50 | Revisão das consultas bloqueadas por excesso de candidatos | [`revisao_limites_nova_amostra_v1`](../reports/revisao_limites_nova_amostra_v1/) |
| 51 | Consolidação dos vínculos e da cobertura | [`recuperacao_consolidada_nova_amostra_v1`](../reports/recuperacao_consolidada_nova_amostra_v1/) |
| 52 | Seleção das faixas com letra | [`amostra_com_letras_candidata_v1`](../reports/amostra_com_letras_candidata_v1/) |
| 53 | Revalidação do cache histórico | [`revalidacao_cache_historico_v1`](../reports/revalidacao_cache_historico_v1/) |
| 54 | Triagem dos gêneros com cobertura deficitária | [`triagem_generos_deficitarios_v1`](../reports/triagem_generos_deficitarios_v1/) |
| 55 | Recuperação das letras desses gêneros | [`recuperacao_generos_deficitarios_v1`](../reports/recuperacao_generos_deficitarios_v1/) |
| 56 | Amostra final de 9.526 faixas | [`amostra_com_letras_candidata_v2`](../reports/amostra_com_letras_candidata_v2/) |

### 3. Modelagem e resultados da monografia

| Script | Etapa | Resultados | Protocolo |
| --- | --- | --- | --- |
| 57 | Classificação ordinal dos quatro modelos | [`classificacao_9526_v1`](../reports/classificacao_9526_v1/) | [Classificação](protocolo_classificacao_9526_v1.md) |
| 58 | Intervalos *bootstrap*, matrizes de confusão e figuras da avaliação | `reports/material_monografia/` | |
| 59 | Tabelas e figuras descritivas da amostra | `reports/material_monografia/` | |
| 60 | Perfis por nível, razões de chances e regressão para duas classes | [`interpretacao_9526_v1`](../reports/interpretacao_9526_v1/), [`comparacao_binaria_9526_v1`](../reports/comparacao_binaria_9526_v1/) | [Interpretação](protocolo_interpretacao_9526_v1.md) |

As figuras e tabelas geradas pelos scripts 39, 58, 59 e 60 foram copiadas para [`reports/monografia_versao_final/`](../reports/monografia_versao_final/).

A classificação reaproveita definições estabelecidas na primeira coorte. Os protocolos correspondentes documentam essas definições: [níveis de popularidade](protocolo_niveis_popularidade_200k_v1.md), [descritores textuais](contrato_representacoes_200k_v1.md), [base de modelagem](protocolo_base_modelagem_200k_v1.md), [coorte aceita](protocolo_coorte_aceita_v1.md), [regressão](protocolo_regressao_200k_v1.md) e [classificação ordinal](protocolo_classificacao_ordinal_200k_v1.md).

## Monografia

As fontes ficam em [`reports/monografia_versao_final/`](../reports/monografia_versao_final/). A compilação usa XeLaTeX com BibTeX, a partir de `main.tex`, com a classe `abntex2`:

```powershell
cd reports/monografia_versao_final
xelatex main; bibtex main; xelatex main; xelatex main
```

O PDF final está em [`output/pdf/TCC_FelipeMacedoCordeiro_Estatistica_UnB_2026.pdf`](../output/pdf/TCC_FelipeMacedoCordeiro_Estatistica_UnB_2026.pdf).

## Testes

Os testes usam dados sintéticos e não precisam das bases locais:

```powershell
.\.venv\Scripts\python.exe -m pytest tests
```
