import test from 'node:test';
import assert from 'node:assert/strict';
import {attentionBase} from '../src/attention.js';
test('el espacio local conecta el portal por el proxy común',()=>{
 assert.equal(attentionBase('', 'localhost'),'/vecinal/');
 assert.equal(attentionBase('', '127.0.0.1'),'/vecinal/');
});
test('una publicación no apunta al localhost del ciudadano',()=>{
 assert.equal(attentionBase('', 'municipio.vercel.app'),null);
 assert.equal(attentionBase('https://atencion.example.org/', 'municipio.vercel.app'),'https://atencion.example.org/');
 assert.throws(()=>attentionBase('http://atencion.example.org', 'municipio.vercel.app'));
 assert.throws(()=>attentionBase('https://secret@example.org', 'municipio.vercel.app'));
 assert.throws(()=>attentionBase('javascript:alert(1)', 'localhost'));
});
