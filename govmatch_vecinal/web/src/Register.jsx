import React,{useState} from 'react';
import {MessageSquarePlus,CheckCircle2,ArrowRight,Camera,Copy,LoaderCircle,Link2,TriangleAlert} from 'lucide-react';

export default function Register({config,api,json,upload}){
 const [country,setCountry]=useState('Perú'),[department,setDepartment]=useState('La Libertad'),[topic,setTopic]=useState('Limpieza urbana'),[title,setTitle]=useState('');
 const [description,setDescription]=useState(''),[location,setLocation]=useState(''),[file,setFile]=useState(null),[lat,setLat]=useState(''),[lon,setLon]=useState(''),[busy,setBusy]=useState(false),[error,setError]=useState(''),[receipt,setReceipt]=useState(null);
 async function submit(e){
  e.preventDefault();setBusy(true);setError('');
  try{
   const photo=file?await upload(file,'report'):null;
   const r=await api('/reports',json('POST',{country,department,topic,title,description,location,latitude:lat===''?null:Number(lat),longitude:lon===''?null:Number(lon),photo_id:photo?.photo_id||null}));
   setReceipt(r);setTitle('');setDescription('');setLocation('');setFile(null);setLat('');setLon('');
  }catch(e){setError(e.message);}finally{setBusy(false);}
 }
 function example(index){const item=config.web_examples[index];setCountry('Perú');setDepartment('La Libertad');setTopic('Vías y baches');setTitle(index===3?'Bache en la calle El Sol':'Bache en la calle Los Pinos');setDescription(item.description);setLocation(item.location);setLat('');setLon('');setReceipt(null);setError('');}
 return <><div className="heading"><p className="eyebrow">UN CANAL REAL PARA LA DEMO</p><h1>Cuéntanos qué necesita atención.</h1><p>Registra tu reclamo o queja e indica dónde ocurre. Recibirás un código para consultar la atención municipal.</p></div>
 <div className="register-layout"><section className="panel"><div className="panel-title"><MessageSquarePlus size={20}/><h2>Registrar reclamo ficticio</h2></div>
 {receipt&&<div className="receipt" role="status"><CheckCircle2 size={24}/><div><strong>Tu reporte quedó registrado</strong><p>Guarda este código para consultar su avance.</p><b className="tracking-code">{receipt.code}</b><div className="actions"><button className="btn secondary" onClick={()=>navigator.clipboard?.writeText(receipt.code).catch(()=>{})}><Copy size={15}/> Copiar código</button><a className="btn primary" href={'#seguimiento/'+receipt.code}>Ver seguimiento <ArrowRight size={16}/></a></div></div></div>}
 {error&&<div className="error" role="alert"><TriangleAlert size={17}/>{error}</div>}
 <form onSubmit={submit}>
  <div className="two-columns"><label>País<select required value={country} onChange={e=>{setCountry(e.target.value);setDepartment(e.target.value==='Perú'?'La Libertad':'');}}>{config.countries.map(v=><option key={v}>{v}</option>)}</select></label>
  <label>Departamento / región<input required minLength={2} maxLength={100} list="departamentos-reclamo" value={department} onChange={e=>setDepartment(e.target.value)} placeholder="Escribe el departamento o región"/><datalist id="departamentos-reclamo">{country==='Perú'&&<option value="La Libertad"/>}</datalist></label></div>
  <div className="two-columns"><label>Problemática<select required value={topic} onChange={e=>setTopic(e.target.value)}>{config.topics.map(v=><option key={v}>{v}</option>)}</select></label><label>Canal<input value="Web" readOnly aria-readonly="true"/><small className="field-note">Ingreso mediante este formulario.</small></label></div>
  <label>Título<input required minLength={5} maxLength={160} value={title} onChange={e=>setTitle(e.target.value)} placeholder="Por ejemplo: acumulación de basura en la vía"/></label>
  <label>Ubicación o referencia de la vía<input required minLength={5} maxLength={200} value={location} onChange={e=>setLocation(e.target.value)} placeholder="Calle, numeración o referencia precisa"/></label>
  <p className="field-note">Indica una dirección precisa dentro del departamento o región seleccionado. Al cambiar de país, completa su región correspondiente.</p>
  <label>Descripción<textarea required minLength={10} maxLength={2000} rows={5} value={description} onChange={e=>setDescription(e.target.value)} placeholder="Describe qué ocurre, desde cuándo y cómo afecta a los vecinos…"/></label>
  <details className="coordinate-details"><summary>Agregar coordenadas, si las conoces</summary><div className="two-columns"><label>Latitud<input type="number" step="any" min="-90" max="90" value={lat} onChange={e=>setLat(e.target.value)}/></label><label>Longitud<input type="number" step="any" min="-180" max="180" value={lon} onChange={e=>setLon(e.target.value)}/></label></div></details>
  <label className="upload"><Camera size={24}/><span><strong>Foto inicial (opcional)</strong><small>JPEG, PNG o WebP · máximo 4 MB · evita personas, placas y datos personales.</small></span><input key={receipt?.code||'initial'} type="file" accept="image/jpeg,image/png,image/webp" onChange={e=>setFile(e.target.files[0]||null)}/></label>
  <button className="btn primary full" disabled={busy}>{busy?<LoaderCircle className="spin" size={18}/>:<ArrowRight size={18}/>} {busy?'Registrando…':'Registrar y generar código'}</button>
 </form></section><aside className="side-stack"><section className="info-card"><span className="icon-circle"><Link2 size={24}/></span><h2>Tu reclamo.<br/>Con seguimiento.</h2><p>La municipalidad recibe el país, la región y la problemática que declares. Revisa el caso, asigna el área y registra la respuesta con evidencia.</p><ol><li>Completa los datos del reclamo.</li><li>Conserva tu código individual.</li><li>Consulta los avances y el cierre.</li></ol></section>
 <section className="panel demo-tools"><p className="eyebrow">PARA REPETIR LA DEMO</p><h3>Carga un ejemplo en el formulario</h3><button className="btn secondary full" onClick={()=>example(0)}>Bache en Los Pinos 120 <ArrowRight size={15}/></button><button className="btn secondary full" onClick={()=>example(3)}>Otro bache: El Sol 850 <ArrowRight size={15}/></button><p>Los ejemplos son ficticios y seleccionan Vías y baches. Debes pulsar Registrar para crear cada reporte web.</p></section></aside></div></>;
}
