import test from 'node:test';
import assert from 'node:assert/strict';
import {serviceResource} from './src/paths.js';
test('API y fotos usan el servicio operativo al acceder desde el espacio municipal',()=>{
 for(const path of ['/api/cases','/api/media/foto','/api/tracking/GV-1234-5678','/api/demo-image/closure']){
  assert.equal(serviceResource(path,'/vecinal/'),'/vecinal'+path);
  assert.equal(serviceResource(path,'/'),path);
 }
 assert.equal(serviceResource('/otro','/vecinal/'),'/otro');
 assert.equal(serviceResource(null,'/vecinal/'),null);
});
