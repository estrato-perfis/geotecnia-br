import json
import math
from pathlib import Path

import pytest

import geotecnia_br as g

VETORES = json.loads((Path(__file__).resolve().parents[2] / "vetores-de-teste.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("v", VETORES["classificacao"])
def test_classificacao(v):
    r = g.classificar_nspt(v["tipo"], v["n"])
    assert r["classe"] == v["classe"]
    assert r["aviso"] is None


@pytest.mark.parametrize("v", VETORES["classificacao_fracao"])
def test_fracao_nao_vira_n(v):
    r = g.classificar_nspt(v["tipo"], v["n"])
    assert r["classe"] is None and r["n"] is None
    assert "fração" in r["aviso"]


def test_n_como_texto_com_virgula():
    assert g.classificar_nspt("areia", "12,0")["classe"] == "Medianamente compacta"


@pytest.mark.parametrize("v", VETORES["classificacao_invalida"])
def test_classificacao_invalida(v):
    with pytest.raises(ValueError):
        g.classificar_nspt(v["tipo"], v["n"])


@pytest.mark.parametrize("v", VETORES["utm"])
def test_utm_ida_e_volta(v):
    r = g.latlon_para_utm(v["lat"], v["lon"])
    tol = VETORES["utm_tolerancia_m"]
    assert abs(r["e"] - v["e"]) < tol and abs(r["n"] - v["n"]) < tol
    assert (r["fuso"], r["hemisferio"], r["epsg"]) == (v["fuso"], v["hemisferio"], v["epsg"])
    lat, lon = g.utm_para_latlon(r["e"], r["n"], r["fuso"], r["hemisferio"])
    # 1 grau de latitude vale cerca de 111 km: 1e-8 grau fica abaixo de 1 mm.
    assert abs(lat - v["lat"]) * 111_320 < VETORES["utm_ida_e_volta_m"]
    assert abs(lon - v["lon"]) * 111_320 * math.cos(math.radians(v["lat"])) < VETORES["utm_ida_e_volta_m"]


def test_utm_para_latlon_a_partir_do_vetor():
    v = VETORES["utm"][0]
    lat, lon = g.utm_para_latlon(v["e"], v["n"], v["fuso"], v["hemisferio"])
    assert abs(lat - v["lat"]) < 1e-7 and abs(lon - v["lon"]) < 1e-7


def test_utm_em_outro_fuso_e_continuo():
    # Forçar o fuso vizinho: a coordenada muda, mas a volta devolve o mesmo ponto.
    r = g.latlon_para_utm(-27.6, -48.55, fuso=23, hemisferio="S")
    assert r["fuso"] == 23 and r["e"] < 500000
    lat, lon = g.utm_para_latlon(r["e"], r["n"], 23, "S")
    assert abs(lat + 27.6) < 1e-9 and abs(lon + 48.55) < 1e-9


@pytest.mark.parametrize("v", VETORES["fuso_pela_longitude"])
def test_fuso(v):
    assert g.fuso_utm(v["lon"]) == v["fuso"]


@pytest.mark.parametrize("v", VETORES["epsg"])
def test_epsg(v):
    assert g.epsg_sirgas2000_utm(v["fuso"], v["hemisferio"]) == v["epsg"]


@pytest.mark.parametrize("v", VETORES["epsg_inexistente"])
def test_epsg_inexistente(v):
    with pytest.raises(ValueError):
        g.epsg_sirgas2000_utm(v["fuso"], v["hemisferio"])


@pytest.mark.parametrize("v", VETORES["carga"])
def test_carga(v):
    assert g.carga_hidraulica(v["cota_boca"], v["profundidade_na"]) == pytest.approx(v["carga"])


@pytest.mark.parametrize("v", VETORES["gradiente_tres_pocos"])
def test_gradiente(v):
    r = g.gradiente_tres_pocos([tuple(p) for p in v["pocos"]])
    assert r["gradiente"] == pytest.approx(v["gradiente"], rel=1e-6)
    assert r["azimute"] == pytest.approx(v["azimute"], abs=1e-6)
    assert r["cardeal"] == v["cardeal"]


@pytest.mark.parametrize("pocos", VETORES["gradiente_alinhados"])
def test_gradiente_alinhados(pocos):
    with pytest.raises(ValueError):
        g.gradiente_tres_pocos([tuple(p) for p in pocos])


def test_gradiente_plano_horizontal():
    r = g.gradiente_tres_pocos([tuple(p) for p in VETORES["gradiente_plano_horizontal"]])
    assert r["gradiente"] == 0 and r["azimute"] is None


@pytest.mark.parametrize("v", VETORES["anelar"])
def test_anelar(v):
    r = g.volume_anelar(v["furo_mm"], v["tubo_externo_mm"], v["comprimento_m"], v["perda_pct"])
    assert r["litros"] == pytest.approx(v["litros"], rel=1e-6)
    assert r["litros_com_perda"] == pytest.approx(v["litros_com_perda"], rel=1e-6)


def test_anelar_furo_menor_que_tubo():
    with pytest.raises(ValueError):
        g.volume_anelar(50, 60, 1)


@pytest.mark.parametrize("v", VETORES["purga"])
def test_purga(v):
    r = g.volume_purga(**v["entrada"])
    assert r["coluna_m"] == pytest.approx(v["coluna_m"])
    assert r["litros_por_volume"] == pytest.approx(v["litros_por_volume"], rel=1e-6)
    assert r["litros_total"] == pytest.approx(v["litros_total"], rel=1e-6)
    if v["minutos"] is None:
        assert r["minutos"] is None
    else:
        assert r["minutos"] == pytest.approx(v["minutos"], rel=1e-6)


@pytest.mark.parametrize("entrada", VETORES["purga_invalida"])
def test_purga_invalida(entrada):
    with pytest.raises(ValueError):
        g.volume_purga(**entrada)


@pytest.mark.parametrize("v", VETORES["sondagens"])
def test_sondagens(v):
    r = g.numero_minimo_sondagens(v["area_m2"])
    assert (r["minimo"], r["tipo"]) == (v["minimo"], v["tipo"])
    assert (r["aviso"] is not None) == (v["tipo"] == "projetista")


@pytest.mark.parametrize("v", VETORES["sondagens_terreno"])
def test_sondagens_terreno(v):
    assert g.sondagens_terreno_sem_planta(v["area_m2"])["estimativa"] == v["estimativa"]


@pytest.mark.parametrize("area", VETORES["sondagens_invalida"])
def test_sondagens_invalida(area):
    with pytest.raises(ValueError):
        g.numero_minimo_sondagens(area)
