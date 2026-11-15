"""geotecnia-br: funções pequenas e testadas de geotecnia e hidrogeologia para o Brasil.

Apoio ao cálculo. Não substitui a norma nem o responsável técnico.
Mais ferramentas e guias: https://estratoperfis.com.br
"""

from .hidraulica import cardeal, carga_hidraulica, gradiente_tres_pocos
from .poco import litros_por_metro_anelar, volume_anelar, volume_purga
from .sondagens import numero_minimo_sondagens, sondagens_terreno_sem_planta
from .spt import classificar_nspt
from .utm import epsg_sirgas2000_utm, fuso_utm, latlon_para_utm, meridiano_central, utm_para_latlon

__version__ = "0.1.0"
__all__ = [
    "cardeal", "carga_hidraulica", "gradiente_tres_pocos", "litros_por_metro_anelar", "volume_anelar",
    "volume_purga", "numero_minimo_sondagens", "sondagens_terreno_sem_planta", "classificar_nspt",
    "epsg_sirgas2000_utm", "fuso_utm", "latlon_para_utm", "meridiano_central", "utm_para_latlon",
]
