import test from 'node:test';
import assert from 'node:assert/strict';
import {MUNICIPAL_NAV,municipalPage,municipalMode,municipalHref} from '../src/navigation.js';
test('el espacio municipal tiene exactamente las cinco secciones solicitadas',()=>{
 assert.deepEqual(MUNICIPAL_NAV.map(x=>x[1]),['Atención municipal','Resumen general','Reclamos vecinales','Asistente GOVTECH','Directorio y fuentes']);
 assert.equal(municipalPage('#atencion/CAS-123'),'atencion');
 assert.equal(municipalPage(''),'atencion');
 assert.equal(municipalPage('#conexion'),'atencion');
});
test('el modo se conserva en la URL y separa Kaggle del prototipo',()=>{
 assert.equal(municipalMode('#kaggle/resumen'),'kaggle');assert.equal(municipalPage('#kaggle/resumen'),'resumen');
 assert.equal(municipalHref('kaggle','directorio'),'#kaggle/directorio');
 assert.equal(municipalMode('#atencion/CAS-1'),'prototipo');assert.equal(municipalPage('#atencion/CAS-1'),'atencion');
 assert.equal(municipalHref('prototipo','resumen'),'#resumen');
});
