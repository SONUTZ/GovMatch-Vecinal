from pathlib import Path
root=Path(__file__).resolve().parents[1]
path=root/'web/src/App.jsx';s=path.read_text(encoding='utf8')
changes={
 "api('/api/dashboard?'+params)":"api('/api/dashboard?'+params,{},token)",
 "api('/api/complaints?'+params+'&page='+pageNumber+'&limit=12')":"api('/api/complaints?'+params+'&page='+pageNumber+'&limit=12',{},token)",
 '[connected,source,filters,pageNumber,tick]);':'[connected,source,filters,pageNumber,tick,token]);',
 "api('/api/complaints?'+queryParams(source,filters)+'&limit=5000')":"api('/api/complaints?'+queryParams(source,filters)+'&limit=5000',{},token)",
 "'/api/import/preview',{method:":"'/api/import/preview?source='+source,{method:",
 'asNumber(summary?.total)':'(summary?asNumber(summary.total):"—")',
}
for old,new in changes.items():
 if old in s:s=s.replace(old,new)
 elif new not in s:raise ValueError('No se encontró el fragmento esperado: '+old)
path.write_text(s,encoding='utf8')
print('Conexión de credencial y origen de importación actualizados.')
