import http from 'node:http';
import {readFile,stat} from 'node:fs/promises';
import path from 'node:path';
const root=path.resolve(import.meta.dirname,'../web/dist');
const webPort=Number(process.env.GOVMATCH_WEB_PORT||8570),vecinalPort=Number(process.env.GOVMATCH_VECINAL_PORT||8580),apiPort=Number(process.env.GOVMATCH_API_PORT||8571);
const mime={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json; charset=utf-8','.csv':'text/csv; charset=utf-8','.svg':'image/svg+xml'};
http.createServer(async(req,res)=>{
 try{
  const url=new URL(req.url,'http://localhost');
  if(url.pathname==='/vecinal'){res.writeHead(302,{Location:'/vecinal/'+url.search});res.end();return;}
  if(url.pathname.startsWith('/vecinal/')){
   const upstream=http.request({hostname:'127.0.0.1',port:vecinalPort,path:url.pathname.slice('/vecinal'.length)+url.search,method:req.method,headers:{...req.headers,host:'127.0.0.1:'+vecinalPort}},response=>{res.writeHead(response.statusCode,response.headers);response.pipe(res);});
   upstream.on('error',()=>{if(!res.headersSent){res.writeHead(502,{'Content-Type':'application/json'});res.end(JSON.stringify({detail:'El portal vecinal no está disponible. Inicia govmatch_vecinal en el puerto 8580.'}));}else res.destroy();});
   req.on('aborted',()=>upstream.destroy());req.pipe(upstream);return;
  }
  if(url.pathname.startsWith('/api/')){
   const upstream=http.request({hostname:'127.0.0.1',port:apiPort,path:req.url,method:req.method,headers:{...req.headers,host:'127.0.0.1:'+apiPort}},response=>{res.writeHead(response.statusCode,response.headers);response.pipe(res);});
   upstream.on('error',()=>{res.writeHead(502,{'Content-Type':'application/json'});res.end(JSON.stringify({detail:'La API local no está disponible.'}));});req.pipe(upstream);return;
  }
  let file=path.resolve(root,'.'+decodeURIComponent(url.pathname));if(!file.startsWith(root+path.sep)&&file!==root){res.writeHead(403);res.end();return;}
  if(url.pathname==='/'||!path.extname(url.pathname))file=path.join(root,'index.html');
  if(!(await stat(file)).isFile())throw Error('No existe');
  res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream','Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'});if(req.method==='HEAD')res.end();else res.end(await readFile(file));
 }catch{res.writeHead(404);res.end('No encontrado');}
}).listen(webPort,'127.0.0.1',()=>console.log('GovMatch React en http://localhost:'+webPort));
