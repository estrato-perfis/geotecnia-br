// Volume anelar (pré-filtro, selo) e volume de purga de poço de monitoramento.
// Diâmetros em mm, comprimentos em m, volumes em litros.

/** Litros por metro do espaço entre a parede do furo (D) e o tubo (d): pi/4 * (D^2 - d^2). Com d = 0, é o tubo cheio. */
export function litrosPorMetroAnelar(furoMm, tuboExternoMm = 0) {
  return ((Math.PI / 4) * (furoMm ** 2 - tuboExternoMm ** 2)) / 1000;
}

/** V = pi/4 * (D^2 - d^2) * L. Devolve litros, litrosPorMetro e litrosComPerda (fator de perda em campo, em %). */
export function volumeAnelar(furoMm, tuboExternoMm, comprimentoM, perdaPct = 0) {
  if (!(furoMm > 0 && tuboExternoMm > 0 && furoMm > tuboExternoMm)) {
    throw new Error('O diâmetro da perfuração precisa ser maior que o diâmetro externo do tubo, e ambos positivos.');
  }
  if (!(comprimentoM >= 0) || !(perdaPct >= 0)) throw new Error('Comprimento e perda não podem ser negativos.');
  const litrosPorMetro = litrosPorMetroAnelar(furoMm, tuboExternoMm);
  const litros = litrosPorMetro * comprimentoM;
  return {litros, litrosPorMetro, litrosComPerda: litros * (1 + perdaPct / 100)};
}

/**
 * Volume de purga = volume da coluna d'água no revestimento x número de volumes.
 * @param {object} p
 * @param {number} p.diametroInternoMm
 * @param {number} p.profundidadeFundoM
 * @param {number} p.profundidadeNaM
 * @param {number} [p.volumes=3] Só ponto de partida: o método e o número de volumes são decisão do responsável técnico.
 * @param {number|null} [p.vazaoLpm] Vazão em L/min, para estimar o tempo.
 * @param {{furoMm:number, tuboExternoMm:number, saturadoM:number, porosidadePct?:number}|null} [p.preFiltro]
 *   Soma, em cada volume, a água do pré-filtro saturado: pi/4 * (D^2 - d_ext^2) * L * porosidade (padrão 30 %).
 * @returns {{colunaM:number, litrosTubo:number, litrosPreFiltro:number|null, litrosPorVolume:number, litrosTotal:number, minutos:number|null}}
 */
export function volumePurga({diametroInternoMm, profundidadeFundoM, profundidadeNaM, volumes = 3, vazaoLpm = null, preFiltro = null}) {
  if (!(diametroInternoMm >= 10 && diametroInternoMm <= 500)) throw new Error('Diâmetro interno do revestimento entre 10 e 500 mm.');
  if (!(profundidadeFundoM > 0 && profundidadeNaM >= 0)) throw new Error("Informe a profundidade do fundo (maior que zero) e a do nível d'água (zero ou mais), em metros.");
  if (!(profundidadeNaM < profundidadeFundoM)) throw new Error("O nível d'água precisa estar acima do fundo do poço: sem coluna d'água, não há o que purgar.");
  if (!(volumes > 0 && volumes <= 20)) throw new Error('Use um número de volumes maior que zero e de até 20.');
  if (vazaoLpm !== null && !(vazaoLpm > 0)) throw new Error('A vazão precisa ser maior que zero (L/min) ou ficar vazia.');
  const colunaM = profundidadeFundoM - profundidadeNaM;
  const litrosTubo = litrosPorMetroAnelar(diametroInternoMm) * colunaM;
  let litrosPreFiltro = null;
  if (preFiltro) {
    const {furoMm, tuboExternoMm, saturadoM, porosidadePct = 30} = preFiltro;
    if (!(furoMm > tuboExternoMm && tuboExternoMm > diametroInternoMm)) {
      throw new Error('Precisa valer: diâmetro da perfuração > diâmetro externo do tubo > diâmetro interno do revestimento.');
    }
    if (!(saturadoM >= 0 && saturadoM <= profundidadeFundoM)) throw new Error('O comprimento saturado do pré-filtro não pode ser negativo nem passar do fundo do poço.');
    if (!(porosidadePct >= 1 && porosidadePct <= 60)) throw new Error('Use uma porosidade entre 1 % e 60 %.');
    litrosPreFiltro = (litrosPorMetroAnelar(furoMm, tuboExternoMm) * saturadoM * porosidadePct) / 100;
  }
  const litrosPorVolume = litrosTubo + (litrosPreFiltro ?? 0);
  const litrosTotal = litrosPorVolume * volumes;
  return {colunaM, litrosTubo, litrosPreFiltro, litrosPorVolume, litrosTotal, minutos: vazaoLpm === null ? null : litrosTotal / vazaoLpm};
}
