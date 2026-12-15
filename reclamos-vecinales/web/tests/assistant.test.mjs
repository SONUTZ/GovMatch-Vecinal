import test from 'node:test';
import assert from 'node:assert/strict';
import {compareRecommendations,publicLink} from '../src/assistant-data.js';
test('compara la misma consulta mostrando cambios de perfil, entradas y salidas reales',()=>{
 const a={query:'Mismo reclamo por varios canales',profile:{channel:'whatsapp',tools:'Excel',technical_capacity:'limitada',budget:'limitado'},options:[{candidate_id:'1',company:'Empresa A',priority:1,score:.4,adjustments:[]},{candidate_id:'2',company:'Empresa B',priority:2,score:.3,adjustments:[]}]};
 const b={...a,profile:{...a.profile,tools:'CRM',technical_capacity:'integracion'},options:[{...a.options[1],priority:1,score:.5,adjustments:[{reason:'Integración declarada',evidence_id:'2:integration'}]}]};
 const result=compareRecommendations(a,b);assert.deepEqual(result.changes.map(x=>x.key),['tools','technical_capacity']);assert.equal(result.rows[0].after,null);assert.equal(result.rows[1].after,1);assert.equal(result.rows[1].reasons[0].evidence_id,'2:integration');
 assert.equal(compareRecommendations(a,{...b,query:'Otro problema'}),null);
});
test('las URLs mostradas como enlaces permiten solo HTTP y HTTPS sin credenciales',()=>{
 assert.equal(publicLink('https://example.org/fuente'),'https://example.org/fuente');
 for(const link of ['javascript:alert(1)','file:///secret','https://user:password@example.org'])assert.equal(publicLink(link),null);
});
