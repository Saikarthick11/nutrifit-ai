import {useState} from 'react';
import {shiftDate} from './data';
import type {Conversation,Food} from './data';
export function DraftDetails({conversation,today,busy,onSubmit,onDirty}:{conversation:Conversation;today:string;busy:boolean;onSubmit:(body:unknown)=>void;onDirty?:()=>void}){
 const draft=conversation.extraction!;
 const workout=draft.intent==='workout_log';
 const incomplete=conversation.status==='draft';
 const [date,setDate]=useState(draft.date??today);
 const [mealType,setMealType]=useState(draft.meal_type??'');
 const [notes,setNotes]=useState(draft.notes??'');
 const [foods,setFoods]=useState<Food[]>(draft.foods.map(f=>({...f,quantity:f.quantity??(['g','gram','grams','oz','ounces','ml','milliliters'].includes(f.unit??'')?null:1),unit:f.unit??(/bread|toast/i.test(f.name)?'slices':/egg/i.test(f.name)?'count':/^honey$/i.test(f.name)?'tsp':'serving')})));
 const [workouts,setWorkouts]=useState(draft.workouts);
 return <details className="meal-details" open={incomplete}><summary>{workout?(incomplete?'Complete workout details':'Edit workout'):draft.intent==='mixed_log'?'Edit meal & workout':'Meal date, occasion & notes'}</summary><form className="entry-details" onChangeCapture={()=>onDirty?.()} onSubmit={e=>{e.preventDefault();onSubmit({version:conversation.version,date,foods,workouts,meal_type:mealType||null,notes});}}>
 <div><h3>{workout?(incomplete?'Complete your workout':'Edit your workout'):'Review your meal'}</h3><p>{workout?'Check the activity date and duration.':'Adjust the amount to what you ate. Suggested servings need your review.'}</p></div>
 <fieldset disabled={busy}><legend>When was this?</legend><div className="date-options">{[['Today',today],['Yesterday',shiftDate(today,-1)]].map(([label,value])=><button key={label} type="button" aria-pressed={date===value} onClick={()=>{setDate(value);onDirty?.();}}>{label} · {value.slice(5)}</button>)}<input aria-label="Entry date" type="date" required max={today} value={date} onChange={e=>setDate(e.target.value)}/></div>
 {draft.foods.length>0&&<div className="meal-context"><label>Meal<select value={mealType} onChange={e=>setMealType(e.target.value)}><option value="">Not specified</option>{['breakfast','lunch','dinner','snack'].map(m=><option value={m} key={m}>{m[0].toUpperCase()+m.slice(1)}</option>)}</select></label><label>Notes (optional)<textarea maxLength={1000} value={notes} onChange={e=>setNotes(e.target.value)} placeholder="Restaurant, occasion, or anything to remember"/></label></div>}
 {foods.map((f,i)=><div className="detail-row" key={i}><strong>{f.name}</strong><label>Amount<input required type="number" min="0.01" max="100000" step="any" value={f.quantity??''} onChange={e=>setFoods(foods.map((v,j)=>j===i?{...v,quantity:e.target.value?Number(e.target.value):null}:v))}/></label><label>Unit<select value={f.unit??''} onChange={e=>setFoods(foods.map((v,j)=>j===i?{...v,unit:e.target.value}:v))}>{Array.from(new Set([f.unit,'serving','bowl','plate','count','slices','g','cups','tbsp','tsp','oz'].filter(Boolean))).map(u=><option key={u!} value={u!}>{u==='count'?'items':u}</option>)}</select></label></div>)}
 {workouts.map((w,i)=><div className="detail-row" key={i}><strong>{w.name}</strong><label>Minutes<input required type="number" min="0.01" max="1440" step="any" value={w.duration_minutes??''} onChange={e=>setWorkouts(workouts.map((v,j)=>j===i?{...v,duration_minutes:e.target.value?Number(e.target.value):null}:v))}/></label></div>)}
 <button type="submit" className="confirm">{incomplete?'Review '+(workout?'workout':'meal')+' →':'Apply changes'}</button></fieldset></form></details>;
}
