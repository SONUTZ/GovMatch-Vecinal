export function compareRecommendations(previous,current){
 if(!previous||previous.query!==current.query)return null;
 const labels={channel:'Canal',tools:'Herramientas',technical_capacity:'Capacidad técnica',budget:'Presupuesto',country:'País',hard_requirements:'Requisitos indispensables'};
 const changes=Object.entries(labels).filter(([key])=>JSON.stringify(previous.profile[key])!==JSON.stringify(current.profile[key])).map(([key,label])=>({key,label,before:previous.profile[key],after:current.profile[key]}));
 const before=new Map(previous.options.map(c=>[c.candidate_id,c])),after=new Map(current.options.map(c=>[c.candidate_id,c]));
 return {changes,rows:[...new Set([...before.keys(),...after.keys()])].map(id=>{const a=before.get(id),b=after.get(id);return {id,company:b?.company||a.company,before:a?.priority??null,after:b?.priority??null,scoreBefore:a?.score??null,scoreAfter:b?.score??null,reasons:(b||a).adjustments||[]};})};
}
export function publicLink(url){try{const value=new URL(url);return ['http:','https:'].includes(value.protocol)&&!value.username&&!value.password?value.href:null;}catch{return null;}}
