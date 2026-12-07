import {useEffect,useState} from 'react';
import {api,formatFoodAmount} from './data';
import {normalizeFoodName,suitableMatches,preparationAlternativeQuery,preparationAlternatives} from './foodMatching';
import {standardPortion,portionAmount,servingOptions,consumedPortion} from './standardPortion';
import type {Food,Conversation} from './data';
import type {PortionSelection} from './mealReviewState';
type Match={fdc_id:number;description:string;data_type:string};
type Detail={fdc_id:number;description:string;portions:{id:number;amount?:number;label:string;grams:number;multiplier?:number;sourceLabel?:string}[]};
const normalizeQuery=(q:string)=>({toast:'bread toasted',egg:'egg whole cooked',eggs:'egg whole cooked'} as Record<string,string>)[q.trim().toLowerCase()]??q.trim();
const searches=new Map<string,Promise<Match[]>>();
function search(q:string){q=normalizeQuery(normalizeFoodName(q));let p=searches.get(q);if(!p){p=api<Match[]>('/foods/search?q='+encodeURIComponent(q));searches.set(q,p);p.catch(()=>searches.delete(q));}return p;}
export function FoodPicker({food,index,conversation,busy,onSelection}:{food:Food;index:number;conversation:Conversation;busy:boolean;onSelection?:(selection:PortionSelection|null|undefined)=>void}){
 const chosen=conversation.nutrition[String(index)];
 const [editing,setEditing]=useState(false),[query,setQuery]=useState(food.name),[matches,setMatches]=useState<Match[]>([]),[detail,setDetail]=useState<Detail|null>(null),[grams,setGrams]=useState(''),[portion,setPortion]=useState(''),[count,setCount]=useState(''),[byWeight,setByWeight]=useState(false),[alternatives,setAlternatives]=useState(false),[loading,setLoading]=useState(false),[error,setError]=useState(''),[retry,setRetry]=useState(0);
 const bread=/^(?:(?:plain|toasted) )?(?:bread|toast)$/i.test(food.name.trim());
 const eggs=/^eggs?$/i.test(food.name.trim());
 const rice=/^(?:(?:plain|cooked) )?rice$/i.test(food.name.trim());
 const [preparation,setPreparation]=useState('');
 const [editAmount,setEditAmount]=useState(false);
 const [suggestedPreparation,setSuggestedPreparation]=useState(false);
 const [otherFood,setOtherFood]=useState(false);
 function openOther(){
  setOtherFood(true);setPreparation('');setDetail(null);setMatches([]);setAlternatives(true);setSuggestedPreparation(false);setError('');setPortion('');setCount('');setGrams('');onSelection?.(null);
 }
 async function findMatches(q:string){
  const exact=suitableMatches(food.name,suitableMatches(q,await search(q)));
  if(exact.length)return {results:exact,suggested:false};
  const broader=preparationAlternativeQuery(food.name);
  return broader?{results:preparationAlternatives(food.name,await search(broader)),suggested:true}:{results:exact,suggested:false};
 }
 function prepare(d:Detail,restore=false){
  setEditAmount(restore);
  d={...d,portions:servingOptions(food.unit,d.portions)};setDetail(d);const unit=eggs?'egg':food.unit;
  const standard=standardPortion(unit,d.portions);
  const measured=['g','gram','grams'].includes((food.unit??'').toLowerCase());
  setPortion(standard?String(standard.id):'');setCount(standard&&food.quantity?String(food.quantity/portionAmount(standard)!):'');
  setByWeight(restore||measured);setGrams(restore?String(chosen?.grams??''):measured?String(food.quantity??''):'');
 }
 async function lookup(q:string){setQuery(q);setDetail(null);setMatches([]);setLoading(true);setError('');try{
  const {results,suggested}=await findMatches(q);setMatches(results);setSuggestedPreparation(suggested);
  if(results.length&&!suggested&&!/^(?:mcdonald['’]?s\s+)?mcflurry$/i.test(q.trim())){prepare(await api<Detail>('/foods/'+results[0].fdc_id));setAlternatives(false);}else setAlternatives(true);
 }catch(e){setError(e instanceof Error?e.message:'Food lookup failed.');}finally{setLoading(false);}}
 useEffect(()=>{
  if(chosen||bread||eggs||rice)return;
  let active=true;setLoading(true);setError('');
  findMatches(food.name).then(async ({results,suggested})=>{if(!active)return;setMatches(results);setSuggestedPreparation(suggested);if(!results.length||suggested||/^(?:mcdonald['’]?s\s+)?mcflurry$/i.test(food.name.trim())){setAlternatives(true);return;}const d=await api<Detail>('/foods/'+results[0].fdc_id);if(active)prepare(d);}).catch(e=>{if(active)setError(e.message);}).finally(()=>{if(active)setLoading(false);});return()=>{active=false;};
 },[food.name,food.quantity,food.unit,retry,!!chosen,bread,eggs,rice]);
 const selected=detail?.portions.find(p=>String(p.id)===portion);
 const valid=!!detail&&!loading&&(byWeight?Number(grams)>0&&Number(grams)<=100000:!!selected&&Number(count)>0&&Number(count)<=10000&&selected.grams*Number(count)<=100000);
 useEffect(()=>{
  if(chosen&&!editing)return;
  onSelection?.(valid?{food_index:index,fdc_id:detail!.fdc_id,...(byWeight?{grams:Number(grams),consumed_quantity:Number(grams),consumed_unit:'grams'}:{portion_id:Number(portion),portion_count:Number(count)*(selected?.multiplier??1),...consumedPortion(food,selected!,Number(count))})}:null);
 },[valid,grams,portion,count,byWeight,detail,editing,index,!!chosen]);
 const ready=chosen&&!editing||valid;
 const reviewedAmount=valid?(byWeight?{quantity:Number(grams),unit:'grams'}:{quantity:consumedPortion(food,selected!,Number(count)).consumed_quantity,unit:consumedPortion(food,selected!,Number(count)).consumed_unit}):food;
 const choices=eggs?[['Boiled','egg whole cooked hard-boiled'],['Scrambled','egg whole cooked scrambled'],['Fried','egg whole cooked fried'],['Poached','egg whole cooked poached']]:bread?['White','Whole wheat','Rye'].map(v=>[v,'bread '+v.toLowerCase()+(/toast/i.test(food.name)?' toasted':'')]):rice?[['White','white rice cooked'],['Brown','brown rice cooked'],['Fried','rice fried']]:[];
 return <article className={'food review-food '+(ready?'food-ready':'')}><div className="review-food-title"><div><h3>{food.name}</h3><span>{formatFoodAmount({...food,...reviewedAmount},false)}</span></div><span className={'food-status '+(ready?'is-ready':'')}>{ready?'✓ Ready':loading?'Finding food…':'Needs review'}</span></div>
 {chosen&&!editing?<div className="reviewed-portion"><p>{chosen.description} · {chosen.grams} g</p><button className="text-action" disabled={busy} onClick={()=>{setEditing(true);onSelection?.(null);if(chosen.fdc_id){setLoading(true);api<Detail>('/foods/'+chosen.fdc_id).then(d=>prepare(d,true)).catch(e=>setError(e.message)).finally(()=>setLoading(false));}}}>Edit amount or food</button></div>:<fieldset disabled={busy||loading}>{chosen&&editing&&<button type="button" className="text-action" onClick={()=>{setEditing(false);onSelection?.(undefined);}}>Cancel edit</button>}
 {!!choices.length&&<div className="preparation-choices"><span>{eggs?'Preparation':bread?'Bread type':'Rice type'}</span><div>{choices.map(([label,q])=><button type="button" key={label} aria-pressed={preparation===label} onClick={()=>{setOtherFood(false);setPreparation(label);void lookup(q);}}>{label}</button>)}<button type="button" aria-pressed={otherFood} onClick={openOther}>Other</button></div></div>}
 {!choices.length&&<button type="button" className="text-action" aria-pressed={otherFood} onClick={openOther}>Other / food not listed</button>}
 {otherFood&&<div className="lookup-notice"><strong>Find another match for {food.name}</strong><p>Try a more specific food name or preparation below. Your entered amount is kept.</p><p>If your food is not listed, select “Save now and add missing nutrition later” at the bottom of the meal review. Nutrition will stay pending until you add a suitable match or a reviewed nutrition label.</p></div>}
 {error&&<div className="lookup-notice" role="alert"><p>{error}</p><button className="text-action" type="button" onClick={()=>{searches.delete(normalizeQuery(normalizeFoodName(query)));void lookup(query);}}>Retry lookup</button></div>}
 {detail&&<>{preparationAlternatives(food.name,[detail]).length>0&&<p className="lookup-notice">You selected a preparation alternative for {food.name}. Nutrition uses this USDA preparation.</p>}<div className="food-match-line"><span>Matched to <strong>{detail.description}</strong></span><button className="text-action" type="button" onClick={()=>setAlternatives(!alternatives)}>Change</button></div>{valid&&!editAmount?<div className="reviewed-portion"><p>{formatFoodAmount({...food,...reviewedAmount},false)} · {byWeight?Number(grams):selected!.grams*Number(count)} g{!byWeight&&<> · estimated using {selected!.label}</>}</p><button type="button" className="text-action" onClick={()=>setEditAmount(true)}>Edit amount</button></div>:<><p className="muted">{valid?'Adjust your amount if needed.':'Choose a serving that matches your amount, or enter its weight.'}</p><div className="amount-method" role="group" aria-label={'Amount method for '+food.name}><button type="button" aria-pressed={!byWeight} onClick={()=>setByWeight(false)}>Serving size</button><button type="button" aria-pressed={byWeight} onClick={()=>setByWeight(true)}>Grams</button></div><div className="review-amounts">{byWeight?<label>Weight (g)<input type="number" min="0.01" max="100000" step="any" value={grams} onChange={e=>setGrams(e.target.value)}/></label>:<><label>Serving<select value={portion} onChange={e=>{setPortion(e.target.value);const p=detail.portions.find(p=>String(p.id)===e.target.value);const compatible=p&&standardPortion(eggs?'egg':food.unit,[p]);setCount(compatible&&food.quantity?String(food.quantity/portionAmount(p)!):'');}}><option value="">Choose a serving size</option>{detail.portions.map(p=><option key={p.id} value={p.id}>{p.label} ({p.grams} g)</option>)}</select></label><label>Number of servings<input type="number" min="0.01" max="10000" step="any" value={count} onChange={e=>setCount(e.target.value)}/></label></>}</div>{valid&&<p className="portion-weight">{byWeight?Number(grams):selected!.grams*Number(count)} g total · included when you save your meal</p>}{!byWeight&&!detail.portions.length&&<p className="muted">No listed serving size for this match. Use a measured weight or choose another food.</p>}{valid&&<button type="button" className="text-action" onClick={()=>setEditAmount(false)}>Done editing amount</button>}</>}<details className="food-source"><summary>USDA source</summary><a href={'https://fdc.nal.usda.gov/food-details/'+detail.fdc_id+'/nutrients'} target="_blank" rel="noreferrer">View nutrition record ↗</a>{selected?.sourceLabel&&<p>Exact spoon conversion from USDA serving: {selected.sourceLabel}. 1 tablespoon = 3 teaspoons.</p>}</details></>}
 {alternatives&&<div className="food-alternatives">{suggestedPreparation&&matches.length>0&&<p className="lookup-notice">No exact preparation match found for {food.name}. These records describe the same food with a different or broader preparation. Choose one only if it is a suitable estimate for your meal.</p>}<label>Find a matching preparation<input value={query} onChange={e=>setQuery(e.target.value)}/></label><button type="button" className="secondary" disabled={!query.trim()} onClick={()=>void lookup(query)}>Search foods</button>{!matches.length&&!error&&<p>No suitable match. You can save this food with nutrition pending.</p>}{matches.map(m=><button className="match" type="button" key={m.fdc_id} onClick={()=>{setLoading(true);api<Detail>('/foods/'+m.fdc_id).then(d=>{prepare(d);setAlternatives(false);}).catch(e=>setError(e.message)).finally(()=>setLoading(false));}}>{m.description}</button>)}</div>}
 {!detail&&!choices.length&&!loading&&!alternatives&&!error&&<p>Choose a food match to calculate nutrition.</p>}
 </fieldset>}</article>;
}
