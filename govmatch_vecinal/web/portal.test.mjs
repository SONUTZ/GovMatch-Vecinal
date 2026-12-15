import test from 'node:test';
import assert from 'node:assert/strict';
import {CITIZEN_NAV,citizenLink,municipalLink} from './src/portal.js';
test('el ciudadano solo tiene registro y consulta, con enlaces entre webs',()=>{
 assert.deepEqual(CITIZEN_NAV.map(x=>x[1]),['Registrar un reclamo','Consultar seguimiento']);
 assert.equal(citizenLink('seguimiento/GV-1234-5678','/vecinal/municipal.html'),'/vecinal/#seguimiento/GV-1234-5678');
 assert.equal(citizenLink('registrar','/municipal.html'),'/#registrar');
 assert.equal(municipalLink('','localhost'),'http://localhost:8570/#atencion');
 assert.equal(municipalLink('','portal.example.org'),null);
 assert.equal(municipalLink('https://municipal.example.org/#atencion'),'https://municipal.example.org/#atencion');
});
