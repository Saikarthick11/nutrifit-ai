type Portion={id:number;amount?:number;label:string;grams:number};
/** FNDDS may omit amount while explicitly naming it in the serving label. */
export function portionAmount(p:Portion):number|undefined {
 if(p.amount&&Number.isFinite(p.amount)&&p.amount>0)return p.amount;
 const match=p.label.match(/^\s*(\d+(?:\.\d+)?)(?:\/(\d+))?\s+/);
 if(!match)return undefined;
 const value=Number(match[1])/(match[2]?Number(match[2]):1);
 return Number.isFinite(value)&&value>0?value:undefined;
}
/** Only preselect a compatible household unit; never invent a gram weight. */
export function standardPortion(unit:string|null|undefined,portions:Portion[]):Portion|undefined {
 const normalized=(unit??'').toLowerCase().replace(/s$/,'');
 if(!normalized||normalized==='count')return undefined;
 const candidates=portions.map(p=>({...p,amount:portionAmount(p)})).filter(p=>p.amount&&p.amount>0&&p.grams>0&&(p.label.toLowerCase().split(/[^a-z]+/).some(t=>t.replace(/s$/,'')===normalized)||(normalized==='egg'&&/^(?:1\s+)?(?:small|medium|large|extra large|jumbo)$/i.test(p.label.trim()))));
 return candidates.find(p=>/medium|regular|large/i.test(p.label))??(candidates.length===1?candidates[0]:undefined);
}
