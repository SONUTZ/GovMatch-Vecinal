export const CHALLENGES_FILE='vw_Desafios_01.csv';
export const CATALOG_FILE='vw_Directorio_Startups_GovTech.csv';
export function datasetOf(data,file){return data?.datasets?.find(d=>d.file===file)||null;}
export function searchDataset(rows,search){const term=search.trim().toLocaleLowerCase();return term?rows.filter(r=>Object.values(r.values).some(v=>String(v||'').toLocaleLowerCase().includes(term))):rows;}
export function challengeText(row){return Object.entries(row.values).filter(([key])=>key.includes('Atencion_Ciudadana')||key.includes('Dentro_de_esta_tematica')||key.includes('Considerando_sus_respuestas_anteriores')).map(([,value])=>value).filter(Boolean).join('\n');}
export function countDeclared(rows,field){const counts=new Map();for(const row of rows){const values=[...new Set(String(row.values[field]||'').split(',').map(v=>v.trim()).filter(Boolean))];for(const value of values.length?values:['No declarado'])counts.set(value,(counts.get(value)||0)+1);}return [...counts].map(([name,value])=>({name,value})).sort((a,b)=>b.value-a.value);}
