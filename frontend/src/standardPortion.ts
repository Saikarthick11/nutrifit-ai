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
 const aliases:Record<string,string>={tsp:'teaspoon',tbsp:'tablespoon',oz:'ounce',g:'gram'};
 const raw=(unit??'').toLowerCase().trim().replace(/s$/,'');
 const normalized=aliases[raw]??raw;
 if(!normalized||normalized==='count')return undefined;
 const candidates=portions.map(p=>({...p,amount:portionAmount(p)})).filter(p=>p.amount&&p.amount>0&&p.grams>0&&(p.label.toLowerCase().split(/[^a-z]+/).some(t=>(aliases[t.replace(/s$/,'')]??t.replace(/s$/,''))===normalized)||(normalized==='egg'&&/^(?:1\s+)?(?:small|medium|large|extra large|jumbo)$/i.test(p.label.trim()))));
 return candidates.find(p=>/medium|regular/i.test(p.label))??candidates.find(p=>/large/i.test(p.label))??(candidates.length===1?candidates[0]:undefined);
}

/** Exact teaspoon/tablespoon volume conversion; weight remains USDA-derived. */
export function servingOptions(unit:string|null|undefined,portions:Portion[]):(Portion&{multiplier?:number;sourceLabel?:string})[]{
 const raw=(unit??'').toLowerCase().replace(/s$/,'');
 const target=raw==='tsp'||raw==='teaspoon'?1:raw==='tbsp'||raw==='tablespoon'?3:null;
 return portions.map(p=>{
  const source=/\b(?:tbsp|tablespoons?)\b/i.test(p.label)?3:/\b(?:tsp|teaspoons?)\b/i.test(p.label)?1:null;
  const amount=portionAmount(p);
  if(!target||!source||target===source||!amount)return p;
  const multiplier=target/source;
  return {...p,label:`${amount} ${target===1?'teaspoon':'tablespoon'}`,grams:p.grams*multiplier,multiplier,sourceLabel:p.label};
 });
}

/** Preserve the entered unit when compatible; otherwise describe the selected serving. */
export function consumedPortion(food:{name:string;unit:string|null},p:Portion,count:number):{consumed_quantity:number;consumed_unit:string}{
 const amount=portionAmount(p);
 if(food.unit&&standardPortion(/^eggs?$/i.test(food.name)?'egg':food.unit,[p]))return {consumed_quantity:count*(amount??1),consumed_unit:food.unit};
 const label=p.label.toLowerCase();
 const unit=/\b(?:teaspoons?|tsp)\b/.test(label)?'teaspoons':/\b(?:tablespoons?|tbsp)\b/.test(label)?'tablespoons':/\bcups?\b/.test(label)?'cups':/\bslices?\b/.test(label)?'slices':/\bpackets?\b/.test(label)?'packets':/^eggs?$/i.test(food.name)?'count':'serving';
 return {consumed_quantity:count*(amount??1),consumed_unit:unit};
}
