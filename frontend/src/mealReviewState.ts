import type {Conversation} from './data';
export type PortionSelection={food_index:number;fdc_id:number;consumed_quantity?:number;consumed_unit?:string;grams?:number;portion_id?:number;portion_count?:number};
export type PortionUpdates=Record<string,PortionSelection|null>;
export function unresolvedFoods(c:Conversation,updates:PortionUpdates):number[]{
 return (c.extraction?.foods??[]).flatMap((_,i)=>Object.hasOwn(updates,String(i))?!updates[String(i)]?[i]:[]:c.nutrition[String(i)]?[]:[i]);
}
/** Stage portions first; the only journal write is the final explicit confirmation. */
export async function saveMealDraft(c:Conversation,updates:PortionUpdates,allowPending:boolean,request:<T>(path:string,body:unknown)=>Promise<T>,onProgress:(c:Conversation)=>void):Promise<Conversation>{
 if(unresolvedFoods(c,updates).some(i=>!!c.nutrition[String(i)]))throw new Error('Finish editing the food amount or cancel the edit before saving.');
 if(unresolvedFoods(c,updates).length&&!allowPending)throw new Error('Review each food amount, or choose to add missing nutrition later.');
 let next=c;
 for(const value of Object.values(updates)){
  if(!value)continue;
  next=await request<Conversation>('/conversations/'+next.id+'/nutrition',{...value,version:next.version});
  onProgress(next);
 }
 return request<Conversation>('/conversations/'+next.id+'/confirm',{version:next.version,allow_pending:allowPending});
}
