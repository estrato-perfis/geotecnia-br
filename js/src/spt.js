// Classificação por N_SPT (faixas da NBR 6484:2020, só os limites numéricos).

// Limite superior inclusivo de cada faixa; null é a faixa final, sem limite.
export const FAIXAS_AREIA = [[4, 'Fofa'], [8, 'Pouco compacta'], [18, 'Medianamente compacta'], [40, 'Compacta'], [null, 'Muito compacta']];
export const FAIXAS_ARGILA = [[2, 'Muito mole'], [5, 'Mole'], [10, 'Média'], [19, 'Rija'], [30, 'Muito rija'], [null, 'Dura']];

const TIPOS = {
  'areia': FAIXAS_AREIA,
  'silte arenoso': FAIXAS_AREIA,
  'argila': FAIXAS_ARGILA,
  'silte argiloso': FAIXAS_ARGILA,
};
const FRACAO = /^\s*(\d+)\s*\/\s*(\d+)\s*$/;

/**
 * Classifica um solo pelo N_SPT.
 * @param {string} tipo "areia" ou "silte arenoso" (compacidade); "argila" ou "silte argiloso" (consistência).
 * @param {number|string} n Número não negativo, ou fração de golpes por penetração em cm (ex.: "30/12").
 *   Uma fração NÃO é extrapolada para N: o resultado vem com classe null e um aviso.
 * @returns {{tipo: string, n: number|null, classe: string|null, grandeza: string, aviso: string|null}}
 */
export function classificarNspt(tipo, n) {
  const chave = String(tipo).trim().toLowerCase();
  const faixas = TIPOS[chave];
  if (!faixas) throw new Error(`Tipo desconhecido: ${JSON.stringify(tipo)}. Use areia, silte arenoso, argila ou silte argiloso.`);
  const grandeza = faixas === FAIXAS_AREIA ? 'compacidade' : 'consistência';
  if (typeof n === 'string') {
    if (FRACAO.test(n)) {
      return {tipo: chave, n: null, classe: null, grandeza, aviso: `${n.trim()} é fração de golpes por penetração (impenetrável ou recusa): não há N_SPT para classificar. Registre a fração como está.`};
    }
    const texto = n.trim().replace(',', '.');
    n = /^\d+(\.\d+)?$/.test(texto) ? Number(texto) : NaN;
  }
  if (typeof n !== 'number' || !Number.isFinite(n) || n < 0) throw new Error(`N_SPT inválido: ${JSON.stringify(n)}. Use um número maior ou igual a zero.`);
  for (const [limite, classe] of faixas) {
    if (limite === null || n <= limite) return {tipo: chave, n, classe, grandeza, aviso: null};
  }
  throw new Error('inalcançável');
}
