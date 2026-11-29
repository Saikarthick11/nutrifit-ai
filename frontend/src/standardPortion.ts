type Portion={id:number;amount?:number;label:string;grams:number};
/** Only preselect a compatible household unit; never invent a gram weight. */
export function standardPortion(unit:string|null|undefined,portions:Portion[]):Portion|undefined {
 const normalized=(unit??'').toLowerCase().replace(/s$/,'');
 if(!normalized||normalized==='count')return undefined;
 const candidates=portions.filter(p=>p.amount&&p.amount>0&&p.grams>0&&(p.label.toLowerCase().split(/[^a-z]+/).some(t=>t.replace(/s$/,'')===normalized)||(normalized==='egg'&&/^(?:1\s+)?(?:small|medium|large|extra large|jumbo)$/i.test(p.label.trim()))));
 return candidates.find(p=>/medium|regular|large/i.test(p.label))??(candidates.length===1?candidates[0]:undefined);
}
