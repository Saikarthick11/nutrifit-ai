import {useState} from 'react';
import {api,dateLabel} from './data';
import type {Conversation} from './data';
import {FoodPicker} from './FoodPicker';
import {saveMealDraft,unresolvedFoods} from './mealReviewState';
import type {PortionUpdates} from './mealReviewState';
export function MealReview({conversation,onChange,onAction,busy,unsavedDetails=false}:{conversation:Conversation;onChange:(c:Conversation)=>void;onAction:(fn:()=>Promise<void>)=>Promise<void>;busy:boolean;unsavedDetails?:boolean}){
 const [updates,setUpdates]=useState<PortionUpdates>({});
 const [allowPending,setAllowPending]=useState(false);
 const foods=conversation.extraction!.foods;
 const missing=unresolvedFoods(conversation,updates);
 const incompleteEdit=missing.some(i=>!!conversation.nutrition[String(i)]);
 return <section id="food-suggestions" className="meal-review"><header className="meal-review-heading"><div><p className="eyebrow">REVIEW YOUR MEAL</p><h3>Food & amounts</h3></div><span>{conversation.extraction?.meal_type??'Meal'} · {dateLabel(conversation.extraction!.date!)}</span></header><p className="meal-review-intro">Check the food and amount you ate. Save everything together when you’re ready.</p>
 <div className="meal-foods">{foods.map((food,i)=><FoodPicker key={`${food.name}-${food.quantity}-${food.unit}-${i}`} food={food} index={i} conversation={conversation} busy={busy} onSelection={selection=>setUpdates(current=>{if(selection===undefined){const next={...current};delete next[String(i)];return next;}return JSON.stringify(current[String(i)])===JSON.stringify(selection)?current:{...current,[String(i)]:selection};})}/>)}</div>
 {conversation.extraction!.workouts.length>0&&<section aria-label="Workout review"><h3>Workout & duration</h3>{conversation.extraction!.workouts.map((w,i)=><p key={i}>{w.name} · {w.duration_minutes} minutes · {dateLabel(conversation.extraction!.date!)}</p>)}<p>Use Edit meal & workout below to make changes.</p></section>}
 {unsavedDetails&&<p className="meal-review-changes" role="status">Apply your detail changes before saving.</p>}
 <footer className="meal-review-footer"><div><strong>{missing.length?`${foods.length-missing.length} of ${foods.length} foods ready`:'Your meal is ready'}</strong><p>{incompleteEdit?'Finish the amount change or cancel the edit.':missing.length?'Some foods still need a match or an amount.':'All selected foods and amounts will be saved together.'}</p>{missing.length>0&&!incompleteEdit&&<label className="pending-choice"><input type="checkbox" disabled={busy} checked={allowPending} onChange={e=>setAllowPending(e.target.checked)}/><span>Save now and add missing nutrition later<small>Only verified nutrition will count toward totals.</small></span></label>}</div><button className="confirm" disabled={busy||unsavedDetails||incompleteEdit||!!missing.length&&!allowPending} onClick={()=>{if(unsavedDetails)return;void onAction(async()=>onChange(await saveMealDraft(conversation,updates,allowPending,api,onChange)));}}>{busy?'Saving…':conversation.edit_source?'Save changes':conversation.extraction!.workouts.length?'Save meal & workout':'Save meal'} <span aria-hidden="true">✓</span></button></footer></section>;
}
