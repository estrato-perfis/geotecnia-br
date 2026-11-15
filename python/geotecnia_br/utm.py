"""UTM SIRGAS 2000 (elipsoide GRS80) <-> latitude e longitude, pela série de Krüger até n^4.

O erro da série dentro do fuso é de ordem de nanômetros. Sem dependências.
"""

from __future__ import annotations

import math

A = 6378137.0
F = 1 / 298.257222101
K0 = 0.9996
E0 = 500000.0
N0_SUL = 10000000.0

_n = F / (2 - F)
_AA = A / (1 + _n) * (1 + _n**2 / 4 + _n**4 / 64)
_ALFA = (
    _n / 2 - 2 * _n**2 / 3 + 5 * _n**3 / 16 + 41 * _n**4 / 180,
    13 * _n**2 / 48 - 3 * _n**3 / 5 + 557 * _n**4 / 1440,
    61 * _n**3 / 240 - 103 * _n**4 / 140,
    49561 * _n**4 / 161280,
)
_BETA = (
    _n / 2 - 2 * _n**2 / 3 + 37 * _n**3 / 96 - _n**4 / 360,
    _n**2 / 48 + _n**3 / 15 - 437 * _n**4 / 1440,
    17 * _n**3 / 480 - 37 * _n**4 / 840,
    4397 * _n**4 / 161280,
)
_DELTA = (
    2 * _n - 2 * _n**2 / 3 - 2 * _n**3 + 116 * _n**4 / 45,
    7 * _n**2 / 3 - 8 * _n**3 / 5 - 227 * _n**4 / 45,
    56 * _n**3 / 15 - 136 * _n**4 / 35,
    4279 * _n**4 / 630,
)


def _hemisferio(h):
    h = str(h).strip().upper()[:1]
    if h not in ("N", "S"):
        raise ValueError("Hemisfério deve ser N ou S.")
    return h


def fuso_utm(longitude):
    """Número do fuso UTM (1 a 60) pela longitude em graus (-180 a 180)."""
    if not -180 <= longitude <= 180:
        raise ValueError("Longitude fora de -180 a 180.")
    return min(60, int((longitude + 180) // 6) + 1)


def meridiano_central(fuso):
    """Longitude do meridiano central do fuso, em graus."""
    return fuso * 6 - 183


def epsg_sirgas2000_utm(fuso, hemisferio):
    """Código EPSG de "SIRGAS 2000 / UTM zone NN" (18S a 25S: 31978 a 31985; 18N a 22N: 31972 a 31976).

    Levanta ValueError para fusos que o SIRGAS 2000 não define no EPSG.
    """
    h = _hemisferio(hemisferio)
    if h == "S" and 18 <= fuso <= 25:
        return 31978 + (fuso - 18)
    if h == "N" and 18 <= fuso <= 22:
        return 31972 + (fuso - 18)
    raise ValueError(f"Não há código EPSG de SIRGAS 2000 / UTM para o fuso {fuso}{h}.")


def latlon_para_utm(latitude, longitude, fuso=None, hemisferio=None):
    """Latitude e longitude (graus) -> UTM. Sem fuso/hemisfério, usa os da própria coordenada.

    Devolve dicionário com e, n, fuso, hemisferio e epsg (None se o EPSG não existir).
    """
    if not -90 <= latitude <= 90:
        raise ValueError("Latitude fora de -90 a 90.")
    if fuso is None:
        fuso = fuso_utm(longitude)
    h = _hemisferio(hemisferio) if hemisferio is not None else ("S" if latitude < 0 else "N")
    lam = math.radians(longitude - meridiano_central(fuso))
    if lam > math.pi:
        lam -= 2 * math.pi
    elif lam < -math.pi:
        lam += 2 * math.pi
    fi = math.radians(latitude)
    raiz = 2 * math.sqrt(_n) / (1 + _n)
    t = math.sinh(math.atanh(math.sin(fi)) - raiz * math.atanh(raiz * math.sin(fi)))
    xi1 = math.atan2(t, math.cos(lam))
    eta1 = math.atanh(math.sin(lam) / math.sqrt(1 + t * t))
    xi = xi1 + sum(a * math.sin(2 * j * xi1) * math.cosh(2 * j * eta1) for j, a in enumerate(_ALFA, 1))
    eta = eta1 + sum(a * math.cos(2 * j * xi1) * math.sinh(2 * j * eta1) for j, a in enumerate(_ALFA, 1))
    e = E0 + K0 * _AA * eta
    n = (N0_SUL if h == "S" else 0.0) + K0 * _AA * xi
    try:
        epsg = epsg_sirgas2000_utm(fuso, h)
    except ValueError:
        epsg = None
    return {"e": e, "n": n, "fuso": fuso, "hemisferio": h, "epsg": epsg}


def utm_para_latlon(e, n, fuso, hemisferio):
    """UTM -> (latitude, longitude) em graus."""
    h = _hemisferio(hemisferio)
    eta = (e - E0) / (K0 * _AA)
    xi = (n - (N0_SUL if h == "S" else 0.0)) / (K0 * _AA)
    xi1 = xi - sum(b * math.sin(2 * j * xi) * math.cosh(2 * j * eta) for j, b in enumerate(_BETA, 1))
    eta1 = eta - sum(b * math.cos(2 * j * xi) * math.sinh(2 * j * eta) for j, b in enumerate(_BETA, 1))
    chi = math.asin(math.sin(xi1) / math.cosh(eta1))
    fi = chi + sum(d * math.sin(2 * j * chi) for j, d in enumerate(_DELTA, 1))
    lam = math.atan2(math.sinh(eta1), math.cos(xi1))
    return math.degrees(fi), meridiano_central(fuso) + math.degrees(lam)
