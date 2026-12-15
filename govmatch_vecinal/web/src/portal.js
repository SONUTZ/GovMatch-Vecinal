import {servicePrefix} from './paths.js';
export const CITIZEN_NAV=[['registrar','Registrar un reclamo'],['seguimiento','Consultar seguimiento']];
export function citizenLink(hash='',pathname=globalThis.location?.pathname||'/'){return (servicePrefix(pathname)||'')+'/'+(hash?'#'+hash:'');}
export function municipalLink(configured='',hostname=globalThis.location?.hostname||'localhost'){
 if(configured){const url=new URL(configured);if(!['http:','https:'].includes(url.protocol)||url.username||url.password)throw Error('La URL municipal debe ser HTTP o HTTPS sin credenciales.');return url.href;}
 return ['localhost','127.0.0.1','[::1]'].includes(hostname)?'http://localhost:8570/#atencion':null;
}
