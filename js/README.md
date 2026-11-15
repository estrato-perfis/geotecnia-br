# geotecnia-br (JavaScript)

Classificação por N<sub>SPT</sub>, UTM SIRGAS 2000 ↔ latitude/longitude, carga hidráulica, gradiente por três poços, volume anelar, volume de purga e número mínimo de sondagens. Módulo ESM, sem dependências. Licença MIT.

```bash
npm install geotecnia-br   # após a publicação
```

```js
import {classificarNspt, latlonParaUtm} from 'geotecnia-br';

classificarNspt('areia', 12).classe;   // 'Medianamente compacta'
latlonParaUtm(-27.6, -48.55);          // fuso 22S, EPSG 31982
```

Documentação completa, exemplos e links para as ferramentas grátis: veja o README principal do repositório e <https://estratoperfis.com.br/ferramentas>.

Apoio ao cálculo. Não substitui a norma nem o responsável técnico.
