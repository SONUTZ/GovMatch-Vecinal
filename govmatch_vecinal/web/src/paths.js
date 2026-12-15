// El portal funciona directamente en 8580 o bajo el proxy /vecinal/ del espacio municipal.
export function servicePrefix(pathname){return pathname==='/vecinal'||pathname.startsWith('/vecinal/')?'/vecinal':'';}
export function serviceResource(path,pathname=globalThis.location?.pathname||'/'){
 return typeof path==='string'&&path.startsWith('/api/')?servicePrefix(pathname)+path:path;
}
