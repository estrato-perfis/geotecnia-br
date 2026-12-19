# geotecnia-br

Funções pequenas, testadas e sem dependências para quem trabalha com geotecnia, hidrogeologia e meio ambiente no Brasil. Existe em **Python** e em **JavaScript** (as duas versões usam os mesmos vetores de teste, em `vetores-de-teste.json`).

> **Aviso.** Isto é apoio ao cálculo. Não substitui a norma técnica nem o responsável técnico. Os números das faixas de classificação e do número de sondagens são limites numéricos citados com a referência; nenhum texto de norma é reproduzido aqui. Confira sempre a norma vigente.

Mantido pela equipe do [Estrato Perfis](https://estratoperfis.com.br), software de perfis de sondagem (SPT, NBR 6484:2020), poços de monitoramento e seções geológicas 2D.

## O que tem

| Função | O que faz | Ferramenta grátis que aprofunda |
|---|---|---|
| Classificação por N<sub>SPT</sub> | Compacidade de areias e siltes arenosos; consistência de argilas e siltes argilosos (faixas da NBR 6484:2020). Fração de golpes como `30/12` não vira N | [Classificação por N<sub>SPT</sub>](https://estratoperfis.com.br/ferramentas/classificacao-nspt-nbr-6484) |
| UTM SIRGAS 2000 ↔ latitude e longitude | Fórmula própria (série de Krüger, GRS80), precisão sub-milimétrica no fuso; fuso pela longitude; código EPSG | [Conversor UTM SIRGAS 2000](https://estratoperfis.com.br/ferramentas/conversor-utm-sirgas-2000) |
| Carga hidráulica | Cota da boca − profundidade do nível d'água | [Cota de camadas e nível d'água](https://estratoperfis.com.br/ferramentas/cota-de-camadas-e-nivel-dagua) |
| Gradiente por três poços | Plano pelas três cargas: gradiente e azimute do fluxo (de carga maior para menor) | [Gradiente hidráulico e velocidade de fluxo](https://estratoperfis.com.br/ferramentas/gradiente-hidraulico-e-velocidade-de-fluxo) e o guia do [mapa potenciométrico](https://estratoperfis.com.br/guias/como-fazer-mapa-potenciometrico) |
| Volume anelar | V = π/4 × (D² − d²) × L, com fator de perda opcional (pré-filtro, selo) | [Pré-filtro e selo de poço de monitoramento](https://estratoperfis.com.br/ferramentas/pre-filtro-e-selo-poco-de-monitoramento) |
| Volume de purga | Coluna d'água × número de volumes, com pré-filtro saturado e porosidade opcionais | [Volume de purga](https://estratoperfis.com.br/ferramentas/volume-de-purga-poco-de-monitoramento) |
| Número mínimo de sondagens | Pela leitura usual da NBR 8036 (1 furo a cada 200 m² até 1.200 m², com mínimos de 2 e 3; mais 1 a cada 400 m² até 2.400 m²; acima, critério do projetista) | [Número de sondagens](https://estratoperfis.com.br/ferramentas/numero-de-sondagens-nbr-8036) |

O que o número de volumes de purga e o número de furos significam em cada obra é decisão do responsável técnico e do órgão ambiental: use os resultados como estimativa.

## Instalação

Os pacotes estão publicados no [PyPI](https://pypi.org/project/geotecnia-br/) e no [npm](https://www.npmjs.com/package/geotecnia-br):

```bash
pip install geotecnia-br
npm install geotecnia-br
```

O código-fonte de cada versão está nas pastas `python/` e `js/` deste repositório.

Para citar: [DOI 10.5281/zenodo.24248198](https://doi.org/10.5281/zenodo.24248198).

## Exemplos (Python)

```python
from geotecnia_br import (
    classificar_nspt, latlon_para_utm, utm_para_latlon, carga_hidraulica,
    gradiente_tres_pocos, volume_anelar, volume_purga, numero_minimo_sondagens,
)

classificar_nspt("areia", 12)["classe"]      # 'Medianamente compacta'
classificar_nspt("argila", "30/12")          # classe None e um aviso: fração não vira N

latlon_para_utm(-27.6, -48.55)
# {'e': 741816.18..., 'n': 6944710.15..., 'fuso': 22, 'hemisferio': 'S', 'epsg': 31982}
utm_para_latlon(741816.18, 6944710.16, 22, "S")   # (-27.6, -48.55)

carga_hidraulica(100.0, 2.5)                 # 97.5

gradiente_tres_pocos([(0, 0, 100), (100, 0, 99), (0, 100, 100)])
# gradiente 0.01, azimute 90 (Leste)

volume_anelar(152.4, 60, 5, perda_pct=15)["litros_com_perda"]   # ~88,6 L
volume_purga(50, 12, 3.5)["litros_total"]    # ~50 L (3 volumes)

numero_minimo_sondagens(1000)                # {'minimo': 5, 'tipo': 'norma', 'aviso': None}
```

## Exemplos (JavaScript)

```js
import {
  classificarNspt, latlonParaUtm, utmParaLatlon, cargaHidraulica,
  gradienteTresPocos, volumeAnelar, volumePurga, numeroMinimoSondagens,
} from 'geotecnia-br';

classificarNspt('areia', 12).classe;         // 'Medianamente compacta'
latlonParaUtm(-27.6, -48.55);                // {e: 741816.18..., n: 6944710.15..., fuso: 22, hemisferio: 'S', epsg: 31982}
utmParaLatlon(741816.18, 6944710.16, 22, 'S'); // {latitude: -27.6, longitude: -48.55}
cargaHidraulica(100, 2.5);                   // 97.5
gradienteTresPocos([[0, 0, 100], [100, 0, 99], [0, 100, 100]]); // {gradiente: 0.01, azimute: 90, cardeal: 'Leste', ...}
volumeAnelar(152.4, 60, 5, 15).litrosComPerda;
volumePurga({diametroInternoMm: 50, profundidadeFundoM: 12, profundidadeNaM: 3.5}).litrosTotal;
numeroMinimoSondagens(1000);                 // {minimo: 5, tipo: 'norma', aviso: null}
```

## Detalhes que importam

- **UTM.** Funciona com as latitudes e longitudes do SIRGAS 2000 (GRS80). Os códigos EPSG de SIRGAS 2000 / UTM existem para os fusos 18S a 25S (31978 a 31985) e 18N a 22N (31972 a 31976); fora deles, a função devolve `epsg: None` / `null` e a conversão continua valendo. Os vetores de referência foram conferidos contra a biblioteca PROJ, com diferença menor que 1e-7 m. Para forçar um fuso vizinho (pontos que cruzam a divisa), passe `fuso` e `hemisferio`.
- **Gradiente.** Recusa três poços alinhados (ou quase) ou coincidentes, porque o plano fica instável. Coordenadas em metros (UTM).
- **Cotas e profundidades** em metros; **diâmetros** em milímetros; **volumes** em litros.

## Testes

```bash
# Python
cd python && pip install pytest && python -m pytest

# JavaScript (Node 18 ou mais novo)
cd js && node --test
```

## Licença

MIT. Veja `LICENSE`. Contribuições são bem-vindas, com testes.
