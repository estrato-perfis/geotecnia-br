"""Carga hidráulica e gradiente por três poços. Tudo em metros."""

from __future__ import annotations

import math

_NOMES_CARDEAIS = ("Norte", "Nordeste", "Leste", "Sudeste", "Sul", "Sudoeste", "Oeste", "Noroeste")
# A altura do triângulo, dividida pelo maior lado, precisa passar disto: abaixo o plano fica instável.
RAZAO_MINIMA_TRIANGULO = 0.05


def carga_hidraulica(cota_boca, profundidade_na):
    """Carga = cota da boca do poço - profundidade do nível d'água (ambas em metros, a profundidade medida da boca)."""
    return cota_boca - profundidade_na


def cardeal(azimute):
    """Ponto cardeal mais próximo do azimute (0 = Norte, sentido horário)."""
    return _NOMES_CARDEAIS[math.floor((azimute % 360) / 45 + 0.5) % 8]


def gradiente_tres_pocos(pocos):
    """Plano h = a + b*E + c*N pelas cargas de três poços.

    pocos: três tuplas (e, n, h). Devolve dicionário com gradiente (adimensional, m/m), azimute do fluxo
    (graus a partir do norte, sentido horário; de carga maior para menor; None se o gradiente é zero),
    cardeal, inclinacao_e e inclinacao_n. Recusa poços alinhados ou coincidentes (ValueError).
    """
    if len(pocos) != 3:
        raise ValueError("Informe exatamente três poços (e, n, h).")
    (e1, n1, h1), (e2, n2, h2), (e3, n3, h3) = pocos
    # Centraliza no primeiro poço: UTM tem números grandes e a conta perderia casas.
    x2, y2, x3, y3 = e2 - e1, n2 - n1, e3 - e1, n3 - n1
    det = x2 * y3 - x3 * y2
    maior = max(math.hypot(x2, y2), math.hypot(x3, y3), math.hypot(x3 - x2, y3 - y2))
    if not maior > 0 or abs(det) / (maior * maior) < RAZAO_MINIMA_TRIANGULO:
        raise ValueError("Os três poços estão alinhados ou quase alinhados (ou dois coincidem): o plano fica instável. Use poços que formem um triângulo bem aberto.")
    d2, d3 = h2 - h1, h3 - h1
    se = (d2 * y3 - d3 * y2) / det
    sn = (x2 * d3 - x3 * d2) / det
    gradiente = math.hypot(se, sn)
    if gradiente < 1e-12:
        return {"gradiente": 0.0, "azimute": None, "cardeal": None, "inclinacao_e": se, "inclinacao_n": sn}
    azimute = (math.degrees(math.atan2(-se, -sn)) + 360) % 360
    return {"gradiente": gradiente, "azimute": azimute, "cardeal": cardeal(azimute), "inclinacao_e": se, "inclinacao_n": sn}
