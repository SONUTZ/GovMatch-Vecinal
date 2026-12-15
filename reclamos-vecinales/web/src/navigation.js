export const MUNICIPAL_NAV=[['atencion','Atención municipal'],['resumen','Resumen general'],['reclamos','Reclamos vecinales'],['asistente','Asistente GOVTECH'],['directorio','Directorio y fuentes']];
export function municipalMode(hash){return hash.replace(/^#/,'').split('/')[0]==='kaggle'?'kaggle':'prototipo';}
export function municipalPage(hash){const parts=hash.replace(/^#/,'').split('/');const page=parts[0]==='kaggle'?parts[1]:parts[0];return MUNICIPAL_NAV.some(([id])=>id===page)?page:'atencion';}
export function municipalHref(mode,page){return '#'+(mode==='kaggle'?'kaggle/':'')+page;}
export const KAGGLE_LABELS={atencion:'Reto multicanal',resumen:'Resumen de Kaggle',reclamos:'Retos del dataset',asistente:'Asistente GOVTECH',directorio:'Directorio y fuentes'};
