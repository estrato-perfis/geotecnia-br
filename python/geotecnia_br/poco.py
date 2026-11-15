"""Volume anelar (pré-filtro, selo) e volume de purga de poço de monitoramento. Diâmetros em mm, comprimentos em m, volumes em litros."""

from __future__ import annotations

import math


def litros_por_metro_anelar(furo_mm, tubo_externo_mm=0.0):
    """Litros por metro do espaço entre a parede do furo (D) e o tubo (d): pi/4 * (D^2 - d^2). Com d = 0, é o tubo cheio."""
    return math.pi / 4 * (furo_mm**2 - tubo_externo_mm**2) / 1000


def volume_anelar(furo_mm, tubo_externo_mm, comprimento_m, perda_pct=0.0):
    """V = pi/4 * (D^2 - d^2) * L. Devolve litros, litros_por_metro e litros_com_perda (fator de perda em campo, em %)."""
    if not (furo_mm > 0 and tubo_externo_mm > 0 and furo_mm > tubo_externo_mm):
        raise ValueError("O diâmetro da perfuração precisa ser maior que o diâmetro externo do tubo, e ambos positivos.")
    if comprimento_m < 0 or perda_pct < 0:
        raise ValueError("Comprimento e perda não podem ser negativos.")
    por_metro = litros_por_metro_anelar(furo_mm, tubo_externo_mm)
    litros = por_metro * comprimento_m
    return {"litros": litros, "litros_por_metro": por_metro, "litros_com_perda": litros * (1 + perda_pct / 100)}


def volume_purga(diametro_interno_mm, profundidade_fundo_m, profundidade_na_m, volumes=3, vazao_lpm=None, pre_filtro=None):
    """Volume de purga = volume da coluna d'água no revestimento x número de volumes.

    pre_filtro (opcional): dicionário com furo_mm, tubo_externo_mm, saturado_m e porosidade_pct (padrão 30).
    Nesse caso soma-se, em cada volume, a água do pré-filtro saturado: pi/4 * (D^2 - d_ext^2) * L * porosidade.
    O número de volumes (padrão 3) é só ponto de partida; o método e o número de volumes são decisão do responsável técnico.
    Devolve coluna_m, litros_tubo, litros_pre_filtro, litros_por_volume, litros_total e minutos (se houver vazão em L/min).
    """
    if not 10 <= diametro_interno_mm <= 500:
        raise ValueError("Diâmetro interno do revestimento entre 10 e 500 mm.")
    if not (profundidade_fundo_m > 0 and profundidade_na_m >= 0):
        raise ValueError("Informe a profundidade do fundo (maior que zero) e a do nível d'água (zero ou mais), em metros.")
    if not profundidade_na_m < profundidade_fundo_m:
        raise ValueError("O nível d'água precisa estar acima do fundo do poço: sem coluna d'água, não há o que purgar.")
    if not 0 < volumes <= 20:
        raise ValueError("Use um número de volumes maior que zero e de até 20.")
    if vazao_lpm is not None and not vazao_lpm > 0:
        raise ValueError("A vazão precisa ser maior que zero (L/min) ou ficar vazia.")
    coluna = profundidade_fundo_m - profundidade_na_m
    litros_tubo = litros_por_metro_anelar(diametro_interno_mm) * coluna
    litros_filtro = None
    if pre_filtro is not None:
        furo = pre_filtro["furo_mm"]
        externo = pre_filtro["tubo_externo_mm"]
        saturado = pre_filtro["saturado_m"]
        poro = pre_filtro.get("porosidade_pct", 30)
        if not furo > externo > diametro_interno_mm:
            raise ValueError("Precisa valer: diâmetro da perfuração > diâmetro externo do tubo > diâmetro interno do revestimento.")
        if not 0 <= saturado <= profundidade_fundo_m:
            raise ValueError("O comprimento saturado do pré-filtro não pode ser negativo nem passar do fundo do poço.")
        if not 1 <= poro <= 60:
            raise ValueError("Use uma porosidade entre 1 % e 60 %.")
        litros_filtro = litros_por_metro_anelar(furo, externo) * saturado * poro / 100
    por_volume = litros_tubo + (litros_filtro or 0.0)
    total = por_volume * volumes
    return {
        "coluna_m": coluna, "litros_tubo": litros_tubo, "litros_pre_filtro": litros_filtro,
        "litros_por_volume": por_volume, "litros_total": total,
        "minutos": None if vazao_lpm is None else total / vazao_lpm,
    }
