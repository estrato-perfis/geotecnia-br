import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname, join} from 'node:path';
import * as g from '../src/index.js';

const aqui = dirname(fileURLToPath(import.meta.url));
const V = JSON.parse(readFileSync(join(aqui, '..', '..', 'vetores-de-teste.json'), 'utf8'));

const perto = (obtido, esperado, tol, msg = '') => assert.ok(Math.abs(obtido - esperado) <= tol, `${msg} obtido ${obtido}, esperado ${esperado} (tol ${tol})`);
const relativo = (obtido, esperado, rel = 1e-6, msg = '') => perto(obtido, esperado, Math.abs(esperado) * rel, msg);

test('classificação por N_SPT', () => {
  for (const v of V.classificacao) {
    const r = g.classificarNspt(v.tipo, v.n);
    assert.equal(r.classe, v.classe, `${v.tipo} N=${v.n}`);
    assert.equal(r.aviso, null);
  }
});

test('fração de golpes não vira N', () => {
  for (const v of V.classificacao_fracao) {
    const r = g.classificarNspt(v.tipo, v.n);
    assert.equal(r.classe, null);
    assert.equal(r.n, null);
    assert.match(r.aviso, /fração/);
  }
});

test('N como texto com vírgula', () => {
  assert.equal(g.classificarNspt('areia', '12,0').classe, 'Medianamente compacta');
});

test('classificação inválida', () => {
  for (const v of V.classificacao_invalida) assert.throws(() => g.classificarNspt(v.tipo, v.n), undefined, JSON.stringify(v));
});

test('UTM: vetores, ida e volta', () => {
  for (const v of V.utm) {
    const r = g.latlonParaUtm(v.lat, v.lon);
    perto(r.e, v.e, V.utm_tolerancia_m, 'E');
    perto(r.n, v.n, V.utm_tolerancia_m, 'N');
    assert.deepEqual([r.fuso, r.hemisferio, r.epsg], [v.fuso, v.hemisferio, v.epsg]);
    const volta = g.utmParaLatlon(r.e, r.n, r.fuso, r.hemisferio);
    perto(volta.latitude * 111320, v.lat * 111320, V.utm_ida_e_volta_m, 'lat');
    perto(volta.longitude * 111320 * Math.cos((v.lat * Math.PI) / 180), v.lon * 111320 * Math.cos((v.lat * Math.PI) / 180), V.utm_ida_e_volta_m, 'lon');
  }
});

test('UTM -> lat/lon a partir do vetor', () => {
  const v = V.utm[0];
  const r = g.utmParaLatlon(v.e, v.n, v.fuso, v.hemisferio);
  perto(r.latitude, v.lat, 1e-7);
  perto(r.longitude, v.lon, 1e-7);
});

test('UTM em outro fuso é contínuo', () => {
  const r = g.latlonParaUtm(-27.6, -48.55, 23, 'S');
  assert.equal(r.fuso, 23);
  assert.ok(r.e < 500000);
  const volta = g.utmParaLatlon(r.e, r.n, 23, 'S');
  perto(volta.latitude, -27.6, 1e-9);
  perto(volta.longitude, -48.55, 1e-9);
});

test('fuso pela longitude e EPSG', () => {
  for (const v of V.fuso_pela_longitude) assert.equal(g.fusoUtm(v.lon), v.fuso, `lon ${v.lon}`);
  for (const v of V.epsg) assert.equal(g.epsgSirgas2000Utm(v.fuso, v.hemisferio), v.epsg);
  for (const v of V.epsg_inexistente) assert.throws(() => g.epsgSirgas2000Utm(v.fuso, v.hemisferio));
});

test('carga hidráulica', () => {
  for (const v of V.carga) relativo(g.cargaHidraulica(v.cota_boca, v.profundidade_na), v.carga);
});

test('gradiente por três poços', () => {
  for (const v of V.gradiente_tres_pocos) {
    const r = g.gradienteTresPocos(v.pocos);
    relativo(r.gradiente, v.gradiente);
    perto(r.azimute, v.azimute, 1e-6, 'azimute');
    assert.equal(r.cardeal, v.cardeal);
  }
  for (const pocos of V.gradiente_alinhados) assert.throws(() => g.gradienteTresPocos(pocos));
  const plano = g.gradienteTresPocos(V.gradiente_plano_horizontal);
  assert.equal(plano.gradiente, 0);
  assert.equal(plano.azimute, null);
});

test('volume anelar', () => {
  for (const v of V.anelar) {
    const r = g.volumeAnelar(v.furo_mm, v.tubo_externo_mm, v.comprimento_m, v.perda_pct);
    relativo(r.litros, v.litros);
    relativo(r.litrosComPerda, v.litros_com_perda);
  }
  assert.throws(() => g.volumeAnelar(50, 60, 1));
});

test('volume de purga', () => {
  for (const v of V.purga) {
    const e = v.entrada;
    const r = g.volumePurga({
      diametroInternoMm: e.diametro_interno_mm, profundidadeFundoM: e.profundidade_fundo_m, profundidadeNaM: e.profundidade_na_m,
      volumes: e.volumes, vazaoLpm: e.vazao_lpm ?? null,
      preFiltro: e.pre_filtro ? {furoMm: e.pre_filtro.furo_mm, tuboExternoMm: e.pre_filtro.tubo_externo_mm, saturadoM: e.pre_filtro.saturado_m, porosidadePct: e.pre_filtro.porosidade_pct} : null,
    });
    relativo(r.colunaM, v.coluna_m);
    relativo(r.litrosPorVolume, v.litros_por_volume);
    relativo(r.litrosTotal, v.litros_total);
    if (v.minutos === null) assert.equal(r.minutos, null);
    else relativo(r.minutos, v.minutos);
  }
  for (const e of V.purga_invalida) {
    assert.throws(() => g.volumePurga({diametroInternoMm: e.diametro_interno_mm, profundidadeFundoM: e.profundidade_fundo_m, profundidadeNaM: e.profundidade_na_m, volumes: e.volumes}));
  }
});

test('número mínimo de sondagens', () => {
  for (const v of V.sondagens) {
    const r = g.numeroMinimoSondagens(v.area_m2);
    assert.deepEqual([r.minimo, r.tipo], [v.minimo, v.tipo], `área ${v.area_m2}`);
    assert.equal(r.aviso !== null, v.tipo === 'projetista');
  }
  for (const v of V.sondagens_terreno) assert.equal(g.sondagensTerrenoSemPlanta(v.area_m2).estimativa, v.estimativa);
  for (const a of V.sondagens_invalida) assert.throws(() => g.numeroMinimoSondagens(a));
});
