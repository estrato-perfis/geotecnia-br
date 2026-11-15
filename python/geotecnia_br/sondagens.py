"""Número mínimo de sondagens pela leitura usual da NBR 8036 (só os limites numéricos; o texto da norma não é reproduzido)."""

from __future__ import annotations

import math


def _passos(area, passo):
    # A tolerância evita que 1200/200 vire 6,0000001 e suba um furo por arredondamento.
    return math.ceil(area / passo - 1e-9)


def _area_valida(area_m2):
    return isinstance(area_m2, (int, float)) and not isinstance(area_m2, bool) and math.isfinite(area_m2) and area_m2 > 0


def numero_minimo_sondagens(area_m2):
    """Área da projeção em planta da edificação (m²) -> número mínimo de furos.

    Até 200 m²: 2. Até 400 m²: 3. Até 1.200 m²: 1 a cada 200 m² (6 em 1.200). De 1.200 a 2.400 m²:
    soma 1 a cada 400 m² acima de 1.200 (9 em 2.400). Acima de 2.400 m² o número é critério do projetista:
    devolve o piso 9, tipo "projetista" e um aviso. Confira sempre a norma e o responsável técnico.
    """
    if not _area_valida(area_m2):
        raise ValueError("A área precisa ser um número maior que zero.")
    if area_m2 <= 200:
        return {"minimo": 2, "tipo": "norma", "aviso": None}
    if area_m2 <= 400:
        return {"minimo": 3, "tipo": "norma", "aviso": None}
    if area_m2 <= 1200:
        return {"minimo": max(3, _passos(area_m2, 200)), "tipo": "norma", "aviso": None}
    if area_m2 <= 2400:
        return {"minimo": 6 + _passos(area_m2 - 1200, 400), "tipo": "norma", "aviso": None}
    return {
        "minimo": 9, "tipo": "projetista",
        "aviso": "Acima de 2.400 m² o número de sondagens é critério do projetista. O valor devolvido é só o piso de referência.",
    }


def sondagens_terreno_sem_planta(area_m2):
    """Terreno sem planta definida: malha com no máximo 100 m entre furos (1 furo por 10.000 m²), mínimo 3. É estimativa."""
    if not _area_valida(area_m2):
        raise ValueError("A área precisa ser um número maior que zero.")
    return {"estimativa": max(3, _passos(area_m2, 10000))}
