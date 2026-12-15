export const present=value=>value||'No registrado';
export function reportsFromCases(cases){return cases.flatMap(c=>c.reports.map(r=>({...r,status:c.status,area:c.area,case_id:c.id})));}
export function filterOperational(rows,filters){return rows.filter(r=>['country','department','topic','status'].every(k=>!filters[k]||present(r[k])===filters[k])&&(!filters.search||[r.code,r.title,r.location,r.description].join(' ').toLocaleLowerCase().includes(filters.search.toLocaleLowerCase())));}
export function groupOperational(rows,key){const counts=new Map();for(const row of rows){const name=present(row[key]);counts.set(name,(counts.get(name)||0)+1);}return [...counts].map(([name,value])=>({name,value})).sort((a,b)=>b.value-a.value);}
