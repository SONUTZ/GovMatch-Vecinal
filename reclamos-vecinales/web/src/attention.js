// El servicio operativo conserva sus propios casos y códigos: no se copia al resumen ficticio.
export function attentionBase(configured='',hostname='localhost') {
  if (configured.trim()) {
    const url=new URL(configured);
    if (!['http:','https:'].includes(url.protocol)||url.username||url.password) throw Error('Configura una URL HTTP o HTTPS sin credenciales para el portal vecinal.');
    if (!['localhost','127.0.0.1','[::1]'].includes(hostname)&&url.protocol!=='https:') throw Error('El portal publicado necesita una dirección HTTPS.');
    return url.origin+url.pathname.replace(/\/$/,'')+'/';
  }
  return ['localhost','127.0.0.1','[::1]'].includes(hostname)?'/vecinal/':null;
}
