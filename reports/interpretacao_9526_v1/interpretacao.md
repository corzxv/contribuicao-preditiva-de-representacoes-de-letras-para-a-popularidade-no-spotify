# Características dos três níveis de popularidade

Análise complementar das 9.526 faixas com letra vinculada. A classe baixa
tem 5.548 faixas (0–19), a média, 2.919 (20–39), e a alta, 1.059 (40–100).
Os cortes se referem ao escore registrado no arquivo Spotify.

## Perfil observado

| Atributo (mediana) | Baixa | Média | Alta |
| --- | ---: | ---: | ---: |
| Instrumentalidade | 0,000846 | 0,0000981 | 0,0000119 |
| Andamento (BPM positivos) | 123,62 | 124,01 | 123,97 |
| Energia | 0,7305 | 0,718 | 0,674 |
| Dançabilidade | 0,537 | 0,553 | 0,630 |
| Ano informado | 2010 | 2014 | 2018 |

A instrumentalidade foi de no máximo 0,01 em 61,10% das faixas baixas,
69,99% das médias e 80,45% das altas. O terceiro quartil desse atributo
caiu de 0,165 na classe baixa para 0,00258 na alta. As medianas de
andamento foram próximas, com quatro andamentos iguais a zero excluídos
apenas da descritiva e dos cenários de andamento.

A composição por gênero também variou. *Dance*, *hip-hop* e *alt-rock*
responderam, respectivamente, por 83, 79 e 65 das 1.059 faixas da classe
alta, juntas 21,44%. As frequências descrevem a coorte vinculada e são
influenciadas pelo universo disponível e pelas cotas de seleção.

## Associação ajustada no Baseline ordinal

Os cinco modelos externos foram recarregados. Para cada incremento, a
razão de chances compara as chances de pertencer a uma classe acima
de cada corte, mantendo fixos os demais preditores, incluindo gênero.
Como o modelo impõe chances proporcionais, o multiplicador é o mesmo
para ambos os cortes. A mediana e a amplitude descrevem a variação
entre os cinco ajustes, cujos conjuntos de treino se sobrepõem.

| Incremento no atributo | Razão de chances mediana (amplitude) | Faixas no cenário | Δ prob. baixa (p.p.) | Δ prob. média (p.p.) | Δ prob. alta (p.p.) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Instrumentalidade +0,10 | 0,968 (0,962–0,976) | 9.302 | +0,57 | −0,33 | −0,25 |
| Andamento +10 BPM | 1,015 (1,008–1,023) | 9.518 | −0,28 | +0,16 | +0,12 |
| Energia +0,10 | 0,902 (0,894–0,913) | 7.425 | +1,85 | −1,03 | −0,82 |
| Dançabilidade +0,10 | 1,134 (1,118–1,141) | 9.409 | −2,25 | +1,26 | +0,99 |
| Ano informado +5 anos | 1,850 (1,837–1,864) | 7.625 | −11,45 | +6,73 | +4,72 |

Por exemplo, cinco anos a mais no campo de ano correspondem a chances
acumuladas estimadas cerca de 85% maiores para o ajuste mediano.
Entre as faixas elegíveis ao cenário, a probabilidade média estimada
de classe alta passou de 7,96% para 12,68%. Esse contraste usa a parte
da coorte em que somar cinco anos permanece no intervalo observado.
Para instrumentalidade, o perfil observado difere entre classes, mas
a associação ajustada para um incremento de 0,10 é de menor magnitude.
Andamento teve associação ajustada pequena para o incremento analisado.

Os cenários usam as probabilidades externas de cada faixa antes e depois
da alteração de um único atributo. Cada incremento tem sua própria base
elegível. Os cenários são descrições dos ajustes, com suporte marginal,
e as amplitudes entre partes são descritivas. A magnitude depende da
unidade escolhida e das covariáveis incluídas. Os achados caracterizam
associações ajustadas na coorte, sujeitas ao desenho de seleção, à forma
linear dos logitos e à disponibilidade de letras.

[Perfil dos 11 atributos](perfil_por_classe.csv) ·
[Composição por gênero](genero_por_classe.csv) ·
[Razões de chances por ajuste](razoes_chances_por_fold.csv) ·
[Cenários de probabilidade](contrastes_probabilidades.csv) ·
[Verificação e selos](resumo_ordinal.json)

## Comparação binária complementar

O pesquisador concluiu as dez partes externas. As métricas abaixo foram
recalculadas a partir das probabilidades salvas e conferidas com os
agregados da execução. Cada comparação usa as mesmas 9.526 faixas e
os mesmos componentes e divisões da avaliação ordinal. Os modelos usam
os 15 preditores do Baseline.

| Evento | Modelo | Perda logarítmica | Brier | Precisão média | AUC-ROC |
| --- | --- | ---: | ---: | ---: | ---: |
| Escore ≥40 | Baseline ordinal | 0,2390 | 0,0694 | 0,5654 | 0,8802 |
| Escore ≥40 | Logística binária | 0,2443 | 0,0701 | 0,5639 | 0,8681 |
| Escore ≥20 | Baseline ordinal | 0,4910 | 0,1587 | 0,8128 | 0,8395 |
| Escore ≥20 | Logística binária | 0,4930 | 0,1593 | 0,8143 | 0,8417 |

No corte principal de 40, o ordinal teve AUC-ROC maior nas cinco partes
externas e perda logarítmica menor em quatro. No corte de 20, a binária
teve AUC-ROC e precisão média ligeiramente maiores no conjunto reunido.
Nesse corte, a perda logarítmica do ordinal foi menor nas cinco partes.
As diferenças descrevem a avaliação agrupada observada.

O sinal das associações com ano, dança, energia e instrumentalidade foi
coerente entre os cortes. As magnitudes variaram. Para +0,10 de
dançabilidade, as razões de chances medianas foram 1,105 no corte 20 e
1,246 no corte 40. Para +0,10 de instrumentalidade, foram 0,968 e 0,938.
Essas comparações caracterizam as associações estimadas em cada fronteira.
Um teste formal de chances proporcionais exigiria um desenho inferencial
próprio.

[Métricas binárias](../comparacao_binaria_9526_v1/metricas_binarias.csv) ·
[Razões de chances binárias](../comparacao_binaria_9526_v1/razoes_chances_binarias.csv) ·
[Resumo da execução](../comparacao_binaria_9526_v1/resumo_binaria.json) ·
[Protocolo](../../docs/protocolo_interpretacao_9526_v1.md)
