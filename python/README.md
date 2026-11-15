# geotecnia-br (Python)

Classificação por N<sub>SPT</sub>, UTM SIRGAS 2000 ↔ latitude/longitude, carga hidráulica, gradiente por três poços, volume anelar, volume de purga e número mínimo de sondagens. Sem dependências. Licença MIT.

```bash
pip install geotecnia-br   # após a publicação
```

```python
from geotecnia_br import classificar_nspt, latlon_para_utm

classificar_nspt("areia", 12)["classe"]   # 'Medianamente compacta'
latlon_para_utm(-27.6, -48.55)            # fuso 22S, EPSG 31982
```

Documentação completa, exemplos e links para as ferramentas grátis: veja o README principal do repositório e <https://estratoperfis.com.br/ferramentas>.

Apoio ao cálculo. Não substitui a norma nem o responsável técnico.
