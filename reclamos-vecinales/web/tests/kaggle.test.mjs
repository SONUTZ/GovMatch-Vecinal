import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {datasetOf,searchDataset,challengeText,countDeclared,CHALLENGES_FILE,CATALOG_FILE} from '../src/kaggle-data.js';
const data=JSON.parse(fs.readFileSync(new URL('../public/kaggle-snapshot.json',import.meta.url),'utf8'));
test('la copia Kaggle contiene solo los dos CSV originales, sin reclamos del prototipo',()=>{
 assert.equal(data.kind,'kaggle_reference');assert.equal(data.is_operational,false);assert.equal(data.complaints,undefined);
 assert.equal(datasetOf(data,CHALLENGES_FILE).rows.length,12);assert.equal(datasetOf(data,CATALOG_FILE).rows.length,352);
 for(const dataset of data.datasets){const bytes=fs.readFileSync(new URL('../../data/'+dataset.file,import.meta.url));assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),dataset.sha256);}
});
test('búsqueda y evidencia mantienen el localizador del reto y los campos originales',()=>{
 const rows=datasetOf(data,CHALLENGES_FILE).rows;const matches=searchDataset(rows,'mismo reclamo');
 assert.equal(matches.length,1);assert.equal(matches[0].record_number,7);assert.ok(challengeText(matches[0]).includes('reclamo'));
 assert.equal(data.base_challenge.official_identifier,null);
});
test('las categorías multivalor no se confunden con municipios únicos',()=>{
 const counts=countDeclared([{values:{sector_vertical:'Atención, Datos, Datos'}},{values:{sector_vertical:'Datos'}},{values:{sector_vertical:''}}],'sector_vertical');
 assert.deepEqual(counts,[{name:'Datos',value:2},{name:'Atención',value:1},{name:'No declarado',value:1}]);
});
