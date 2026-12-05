export type Food = {name:string;quantity:number|null;unit:string|null};
export type NutrientKey = 'kcal'|'protein_g'|'carbs_g'|'fat_g';
export type Nutrients = Record<NutrientKey,number|null>;
export type Nutrition = {cache?:{cached:boolean;stale:boolean;fetched_at:string};source?:'nutrition_label';fdc_id?:number;description:string;grams:number|null;portion_source:string;source_url?:string;nutrients:Nutrients};
export type Draft = {meal_type?:'breakfast'|'lunch'|'dinner'|'snack'|null;notes?:string;intent:string;date:string|null;end_date:string|null;foods:Food[];workouts:{name:string;duration_minutes:number|null}[]};
export type Entry = {id:string;date:string;extraction:Draft;nutrition:Record<string,Nutrition>};
export type History = {start:string;end:string;known_totals:Record<NutrientKey,number>;foods_missing_nutrients:Record<NutrientKey,number>;records:Entry[]};
export type Conversation = {label_review?:Record<string,unknown>;edit_source?:string;edit_source_version?:number;id:string;version:number;mode:'baseline'|'llm';status:string;reply:string;messages:{role:string;content:string}[];extraction:Draft|null;nutrition:Record<string,Nutrition>;history?:History};
export type Config = {llm_configured:boolean;usda_configured:boolean;llm_provider:string;llm_model:string;database:string;timezone:string};
export const nutrientKeys:NutrientKey[]=['kcal','protein_g','carbs_g','fat_g'];
export const nutrientLabels:Record<NutrientKey,string>={kcal:'Calories',protein_g:'Protein',carbs_g:'Carbs',fat_g:'Fat'};
export function dateInZone(timezone:string,now=new Date()):string {
 const parts=new Intl.DateTimeFormat('en-US',{timeZone:timezone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);
 const part=(name:string)=>parts.find(p=>p.type===name)!.value;
 return `${part('year')}-${part('month')}-${part('day')}`;
}
export function shiftDate(day:string,offset:number):string {
 const d=new Date(day+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+offset);return d.toISOString().slice(0,10);
}
export function dateLabel(day:string,short=false):string {
 return new Intl.DateTimeFormat('en-US',{timeZone:'UTC',...(short?{weekday:'short'}:{weekday:'long',month:'short',day:'numeric'})}).format(new Date(day+'T12:00:00Z'));
}
export function summarize(entries:Entry[]) {
 const totals=Object.fromEntries(nutrientKeys.map(k=>[k,0])) as Record<NutrientKey,number>;
 const missing={...totals},known={...totals};
 let meals=0,workouts=0,minutes=0,foods=0;
 for(const entry of entries){
  if(['meal_log','mixed_log'].includes(entry.extraction.intent)){
   meals++;
   for(let i=0;i<entry.extraction.foods.length;i++){
    foods++;
    for(const k of nutrientKeys){const value=entry.nutrition[String(i)]?.nutrients[k];if(typeof value==='number'&&Number.isFinite(value)){totals[k]+=value;known[k]++;}else missing[k]++;}
   }
  }
  if(['workout_log','mixed_log'].includes(entry.extraction.intent)){
   workouts+=entry.extraction.workouts.length;
   minutes+=entry.extraction.workouts.reduce((sum,w)=>sum+(w.duration_minutes??0),0);
  }
 }
 return {totals,missing,known,meals,workouts,minutes,foods};
}
export function weekSeries(entries:Entry[],end:string){return Array.from({length:7},(_,i)=>{const day=shiftDate(end,i-6);return {day,...summarize(entries.filter(r=>r.date===day))};});}
export async function api<T>(path:string,body?:unknown):Promise<T>{
 let response:Response;
 try {response=await fetch('/api'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});}catch{throw new Error('Unable to connect. Please try again in a moment.');}
 let data:any;
 try{data=await response.json();}catch{throw new Error('The service is unavailable. Please try again in a moment.');}
 if(!response.ok)throw new Error(typeof data.detail==='string'?data.detail:'Please check the entered values.');
 return data as T;
}

export function formatFoodAmount(food:Food,includeName=true):string {
 const quantity=food.quantity==null?'Amount needed':food.quantity.toLocaleString('en-US',{maximumFractionDigits:3});
 const raw=food.unit??'';
 const unit=raw==='count'?'':food.quantity===1?({slices:'slice',grams:'gram',teaspoons:'teaspoon',tablespoons:'tablespoon',cups:'cup',servings:'serving',packets:'packet'} as Record<string,string>)[raw]??raw:raw;
 return [quantity,unit,includeName?food.name:''].filter(Boolean).join(' ');
}
export function formatNutrient(value:number|null):string {
 if(value==null)return 'Unknown';
 return value>0&&value<0.1?'<0.1':value.toLocaleString('en-US',{maximumFractionDigits:1});
}

export function workoutSummary(entries:Entry[]){
 const aliases:Record<string,string>={run:'running',ran:'running',walk:'walking',walked:'walking','weight lifting':'weight training',weightlifting:'weight training','strength training':'weight training','resistance training':'weight training',weights:'weight training','lifted weights':'weight training','lift weights':'weight training'};
 const sessions=entries.filter(e=>['workout_log','mixed_log'].includes(e.extraction.intent)).flatMap(e=>e.extraction.workouts.map(w=>{
  const raw=w.name.toLowerCase().replace(/[^\w ]/g,' ').replace(/\s+/g,' ').trim().replace(/ sessions?$/,'');
  return {date:e.date,name:aliases[raw]??raw,minutes:typeof w.duration_minutes==='number'&&Number.isFinite(w.duration_minutes)&&w.duration_minutes>0?w.duration_minutes:null};
 })).sort((a,b)=>a.date.localeCompare(b.date)||a.name.localeCompare(b.name));
 const activities=Array.from(new Set(sessions.map(s=>s.name))).map(name=>{const rows=sessions.filter(s=>s.name===name);return {name,sessions:rows.length,minutes:rows.reduce((n,s)=>n+(s.minutes??0),0),known:rows.filter(s=>s.minutes!==null).length,days:new Set(rows.map(s=>s.date)).size};});
 return {sessions,activities,count:sessions.length,days:new Set(sessions.map(s=>s.date)).size,minutes:sessions.reduce((n,s)=>n+(s.minutes??0),0),known:sessions.filter(s=>s.minutes!==null).length};
}
