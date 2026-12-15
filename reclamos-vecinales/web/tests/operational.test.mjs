import test from 'node:test';
import assert from 'node:assert/strict';
import {reportsFromCases,filterOperational,groupOperational} from '../src/operational-data.js';
test('resumen y tabla conservan cuatro códigos y dos casos después de vincular tres reportes',()=>{
 const rows=reportsFromCases([{id:'CAS-1',status:'Resuelto',area:'Obras públicas',reports:[1,2,3].map(n=>({code:'GV-'+n,country:'Perú',department:'La Libertad',topic:'Vías y baches',location:'Calle Los Pinos 120'}))},{id:'CAS-2',status:'Recibido',reports:[{code:'GV-4',country:'Argentina',department:'Córdoba',topic:'Limpieza urbana'}]}]);
 assert.equal(rows.length,4);assert.equal(new Set(rows.map(r=>r.case_id)).size,2);
 assert.deepEqual(groupOperational(rows,'status'),[{name:'Resuelto',value:3},{name:'Recibido',value:1}]);
 const peru=filterOperational(rows,{country:'Perú',status:'Resuelto'});assert.equal(peru.length,3);assert.equal(new Set(peru.map(r=>r.case_id)).size,1);
 assert.equal(filterOperational(rows,{search:'GV-4'})[0].status,'Recibido');
 assert.equal(groupOperational(peru,'country').reduce((n,v)=>n+v.value,0),peru.length);
});
test('el territorio faltante se informa sin inventar país o región',()=>{
 const rows=reportsFromCases([{id:'CAS-1',status:'Recibido',reports:[{code:'GV-1',country:null,department:null}]}]);
 assert.deepEqual(groupOperational(rows,'country'),[{name:'No registrado',value:1}]);
 assert.equal(filterOperational(rows,{country:'Perú'}).length,0);
 assert.equal(filterOperational(rows,{department:'No registrado'}).length,1);
});
