# Avaliação da contribuição das letras de música para a classificação da popularidade no Spotify

Trabalho de Conclusão de Curso de **Felipe Macedo Cordeiro**, Bacharelado em Estatística, Universidade de Brasília (2026). Orientação: **Prof. Leandro Tavares Correia**.

📄 **[Monografia (PDF)](output/pdf/TCC_FelipeMacedoCordeiro_Estatistica_UnB_2026.pdf)** · [Fontes LaTeX](reports/monografia_versao_final/)

## Resumo

O estudo avalia se representações das letras acrescentam informação aos atributos acústicos e aos metadados do Spotify na classificação da popularidade em três níveis (baixa, média e alta). A partir de uma amostra estratificada do catálogo, as letras foram vinculadas a uma cópia local da base LRCLIB, resultando em 9.526 faixas com letra verificada. Quatro especificações de regressão logística ordinal foram comparadas sob a mesma validação cruzada agrupada 5×3:

| Modelo | Preditores |
| --- | --- |
| Baseline | Atributos acústicos e metadados |
| Tradicional | Baseline + 21 descritores textuais (tamanho, repetição, diversidade lexical, pontuação) |
| Profundo | Baseline + embeddings multilíngues das letras (`intfloat/multilingual-e5-small`) |
| Combinado | Baseline + descritores textuais + embeddings |

As diferenças de acurácia balanceada em relação ao Baseline ficaram abaixo de um ponto percentual. Os embeddings melhoraram a identificação das faixas de popularidade alta, com perda nas classes baixa e média.

## Principais resultados

- [Desempenho dos quatro modelos](reports/classificacao_9526_v1/interpretacao_resultados.md)
- [Perfis por nível de popularidade e razões de chances](reports/interpretacao_9526_v1/interpretacao.md)
- [Comparação com a regressão logística para duas classes](reports/comparacao_binaria_9526_v1/)
- [Descrição do catálogo completo](reports/descritiva_catalogo_completo_v1/)

## Organização do repositório

| Pasta | Conteúdo |
| --- | --- |
| [`scripts/`](scripts/) | Um script por etapa, numerados na ordem de execução |
| [`src/tcc_music_popularity/`](src/tcc_music_popularity/) | Funções usadas pelos scripts (amostragem, vinculação de letras, representações, modelos) |
| [`configs/`](configs/) | Parâmetros da amostragem, dos níveis de popularidade e dos modelos |
| [`docs/`](docs/) | Guia de reprodução e protocolos de cada etapa |
| [`reports/`](reports/) | Resultados agregados de cada etapa e fontes da monografia |
| [`tests/`](tests/) | Testes das funções, executáveis sem os dados |

O [guia de reprodução](docs/REPRODUCAO.md) descreve as dependências, as fontes de dados e a sequência dos scripts.

## Dados

Os dados não são versionados. O catálogo do Spotify vem do [Kaggle](https://www.kaggle.com/datasets/amitanshjoshi/spotify-1million-tracks) e as letras, do dump público da [LRCLIB](https://lrclib.net/). Por direitos autorais, nenhuma letra é publicada aqui: os relatórios contêm apenas contagens, métricas e somas de verificação.

## Licença

Código sob a licença [MIT](LICENSE).
