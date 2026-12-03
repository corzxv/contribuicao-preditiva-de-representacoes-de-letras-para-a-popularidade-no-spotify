# Interpretação da popularidade nas 9.526 faixas com letra

A análise é complementar à avaliação ordinal do script 57 e usa a mesma
coorte. A resposta tem níveis baixa (0–19), média (20–39) e alta (40–100).
Cada faixa recebe o mesmo peso. A análise descreve o escore registrado
no arquivo Spotify e os ajustes da coorte com letra vinculada.

## Perfis e interpretação dos ajustes ordinais salvos

Na raiz do projeto, execute:

~~~powershell
& ".\.venv\Scripts\python.exe" ".\scripts\60_interpretar_popularidade_9526.py" interpretar
~~~

A etapa confere os selos da seleção, dos folds e das probabilidades do
script 57. Confere também os modelos do Baseline e as respectivas
previsões externas por parte antes de interpretar os coeficientes. Lê
as colunas numéricas e o gênero da seleção selada, sem carregar letras,
embeddings, catálogo integral ou modelos profundos. A preparação usa as
regras de validade do Baseline. A descrição considera valores válidos,
com exclusão dos zeros de andamento apenas nos resumos e cenários de
andamento. A instrumentalidade é o atributo do Spotify em escala 0–1.
A tabulação de valores até 0,01 ilustra a concentração perto de zero.

Para cada um dos cinco ajustes externos, o coeficiente padronizado é
dividido pelo desvio-padrão usado no treino. A razão de chances de estar
acima de cada fronteira ordinal para um incremento δ é exp(δβ/s),
com β na escala padronizada e s na unidade original. Os incrementos
são 0,10 para instrumentalidade, energia e dançabilidade, 10 BPM para
andamento e cinco anos para o ano informado. As razões referem-se à
mesma mudança na chance acumulada para ambos os cortes.

Os cenários de probabilidade preservam os demais preditores de cada
faixa. Somam δβ/s aos dois logitos cumulativos superiores recuperados
das previsões externas seladas. A diferença entre os logitos deve
reproduzir a distância entre os dois limiares do modelo. Os cenários
usam valores válidos e que, após o incremento, não ultrapassam o
máximo observado do atributo. Cada atributo tem seu próprio
denominador. O suporte marginal não garante que toda combinação de
preditores seja comum. As probabilidades são mudanças estimadas pelo
modelo em cenários, com finalidade descritiva. As amplitudes dos
cinco ajustes mostram variação entre partes com treinos sobrepostos.

Os agregados e selos ficam em `reports/interpretacao_9526_v1`. A tabela
de gênero mostra contagens e porcentagens dentro de cada classe. Os
resultados são resumidos em `interpretacao.md`.

## Logística binária complementar

**Execução real manual pelo pesquisador.** Os caminhos completos abaixo
permitem iniciar o comando de qualquer pasta no PowerShell deste computador.

~~~powershell
& 'C:\Users\Concursos Felipe\Documents\UnB\TCC\.venv\Scripts\python.exe' -u 'C:\Users\Concursos Felipe\Documents\UnB\TCC\scripts\60_interpretar_popularidade_9526.py' binaria
~~~

O comando lê o CSV Spotify selado para recuperar os campos categóricos
de origem da coorte. Antes do ajuste, verifica se o Baseline ordinal
recarregado reproduz as probabilidades externas do script 57 em
todas as 9.526 faixas. A etapa usa apenas os 15 preditores do Baseline.
O desfecho complementar principal é escore a partir de 40. O corte
20 permite comparar descritivamente as associações nos dois limiares.

Em ambos os cortes, as cinco partes externas e as três internas são
as mesmas da avaliação ordinal. Imputação, padronização e codificação
categórica são estimadas em cada treino. A logística binária usa
intercepto e penalização L2, com pesos iguais. A grade de intensidades
é 0,001, 0,01, 0,1 e 1 na escala da perda média. A seleção minimiza a
perda logarítmica reunida das previsões internas. Empates numéricos
favorecem a maior penalização. Cada ajuste escolhido gera probabilidades
uma única vez para o respectivo conjunto externo.

Para cada corte, a referência usa as probabilidades externas do Baseline
ordinal, somando as classes acima da fronteira. Comparam-se perda
logarítmica, Brier, precisão média (*average precision*) e área sob a ROC
nas mesmas observações. Os resultados por parte ajudam a avaliar a
variação. As razões de chances dos dois binários serão descritas
nas mesmas unidades do ordinal.

O console informa o progresso por corte e parte. Se houver interrupção,
repita o mesmo comando. As 10 partes são guardadas em
`data/derived/private_interpretacao_9526_v1/binaria`, cada uma com selo
e resumo da seleção. Partes compatíveis concluídas são reutilizadas.
As previsões individuais do checkpoint ficam locais. Os resultados
agregados vão para `reports/comparacao_binaria_9526_v1`. A conclusão
é confirmada por `resumo_binaria.json` com `completed: true`,
`n: 9526` e `external_parts: 10`. Para a revisão, use esse resumo e
os três CSVs de métricas, razões de chances e seleção.
