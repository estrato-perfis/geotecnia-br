// Número mínimo de sondagens pela leitura usual da NBR 8036 (só os limites numéricos; o texto da norma não é reproduzido).

// A tolerância evita que 1200/200 vire 6,0000001 e suba um furo por arredondamento.
const passos = (area, passo) => Math.ceil(area / passo - 1e-9);
const areaValida = (a) => typeof a === 'number' && Number.isFinite(a) && a > 0;

/**
 * Área da projeção em planta da edificação (m²) -> número mínimo de furos.
 * Até 200 m²: 2. Até 400 m²: 3. Até 1.200 m²: 1 a cada 200 m² (6 em 1.200). De 1.200 a 2.400 m²:
 * soma 1 a cada 400 m² acima de 1.200 (9 em 2.400). Acima de 2.400 m² o número é critério do projetista:
 * devolve o piso 9, tipo "projetista" e um aviso. Confira sempre a norma e o responsável técnico.
 * @returns {{minimo: number, tipo: 'norma'|'projetista', aviso: string|null}}
 */
export function numeroMinimoSondagens(areaM2) {
  if (!areaValida(areaM2)) throw new Error('A área precisa ser um número maior que zero.');
  if (areaM2 <= 200) return {minimo: 2, tipo: 'norma', aviso: null};
  if (areaM2 <= 400) return {minimo: 3, tipo: 'norma', aviso: null};
  if (areaM2 <= 1200) return {minimo: Math.max(3, passos(areaM2, 200)), tipo: 'norma', aviso: null};
  if (areaM2 <= 2400) return {minimo: 6 + passos(areaM2 - 1200, 400), tipo: 'norma', aviso: null};
  return {minimo: 9, tipo: 'projetista', aviso: 'Acima de 2.400 m² o número de sondagens é critério do projetista. O valor devolvido é só o piso de referência.'};
}

/** Terreno sem planta definida: malha com no máximo 100 m entre furos (1 furo por 10.000 m²), mínimo 3. É estimativa. */
export function sondagensTerrenoSemPlanta(areaM2) {
  if (!areaValida(areaM2)) throw new Error('A área precisa ser um número maior que zero.');
  return {estimativa: Math.max(3, passos(areaM2, 10000))};
}
