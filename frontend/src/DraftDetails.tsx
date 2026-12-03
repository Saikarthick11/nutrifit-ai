import {useState} from 'react';
import {shiftDate} from './data';
import type {Conversation} from './data';
export function DraftDetails({conversation,today,busy,onSubmit}:{conversation:Conversation;today:string;busy:boolean;onSubmit:(body:unknown)=>void}){
 const draft=conversation.extraction!;
 const [date,setDate]=useState(draft.date??today);
 const [foods,setFoods]=useState(draft.foods.map(f=>({...f,unit:f.unit??(/bread|toast/i.test(f.name)?'slices':/egg/i.test(f.name)?'count':'g')})));
 const [workouts,setWorkouts]=useState(draft.workouts);
 return <form className="entry-details" onSubmit={e=>{e.preventDefault();onSubmit({version:conversation.version,date,foods,workouts});}}>
 <div><h3>Complete your entry</h3><p>Check the details below, then continue to review.</p></div>
 <fieldset disabled={busy}><legend>When was this?</legend><div className="date-options">{[['Today',today],['Yesterday',shiftDate(today,-1)]].map(([label,value])=><button key={label} type="button" aria-pressed={date===value} onClick={()=>setDate(value)}>{label}</button>)}<input aria-label="Entry date" type="date" required max={today} value={date} onChange={e=>setDate(e.target.value)}/></div>
 {foods.map((f,i)=><div className="detail-row" key={i}><strong>{f.name}</strong><label>Amount<input required type="number" min="0.01" max="100000" step="any" value={f.quantity??''} onChange={e=>setFoods(foods.map((v,j)=>j===i?{...v,quantity:e.target.value?Number(e.target.value):null}:v))}/></label><label>Unit<select value={f.unit??''} onChange={e=>setFoods(foods.map((v,j)=>j===i?{...v,unit:e.target.value}:v))}>{Array.from(new Set([f.unit,'count','slices','g','cups','tbsp','tsp','oz'].filter(Boolean))).map(u=><option key={u!} value={u!}>{u==='count'?'items':u}</option>)}</select></label></div>)}
 {workouts.map((w,i)=><div className="detail-row" key={i}><strong>{w.name}</strong><label>Minutes<input required type="number" min="0.01" max="1440" step="any" value={w.duration_minutes??''} onChange={e=>setWorkouts(workouts.map((v,j)=>j===i?{...v,duration_minutes:e.target.value?Number(e.target.value):null}:v))}/></label></div>)}
 <button type="submit" className="confirm">Continue to review →</button></fieldset></form>;
}
