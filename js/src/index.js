// geotecnia-br: funções pequenas e testadas de geotecnia e hidrogeologia para o Brasil.
// Apoio ao cálculo. Não substitui a norma nem o responsável técnico.
// Mais ferramentas e guias: https://estratoperfis.com.br

export {classificarNspt, FAIXAS_AREIA, FAIXAS_ARGILA} from './spt.js';
export {latlonParaUtm, utmParaLatlon, fusoUtm, meridianoCentral, epsgSirgas2000Utm} from './utm.js';
export {cargaHidraulica, gradienteTresPocos, cardeal} from './hidraulica.js';
export {litrosPorMetroAnelar, volumeAnelar, volumePurga} from './poco.js';
export {numeroMinimoSondagens, sondagensTerrenoSemPlanta} from './sondagens.js';
