/** Conservative candidate screening: a search hit is not evidence of food identity. */
export function suitableFood(query:string, description:string):boolean {
 const normalize=(value:string)=>value.toLowerCase().replace(/\beggs\b/g,'egg').replace(/hard[- ]boiled/g,'boiled').replace(/whole[- ]wheat/g,'whole wheat').replace(/skinless/g,'meat only').replace(/toast(?:ed)?\b/g,'bread toasted').replace(/roast(?:ed)?\b/g,'roasted').replace(/\bchips\b/g,'chip').replace(/\bbananas\b/g,'banana').replace(/[^a-z0-9]+/g,' ').trim();
 const q=normalize(query), d=normalize(description);
 const tokens=d.split(' ');
 const required=q.split(' ').filter(t=>!['a','an','the','of','and','plain','some'].includes(t));
 if(!required.length||!required.every(t=>tokens.includes(t)))return false;
 // Keep plain foods separate from mixed dishes and added ingredients.
 if(/\b(with|sandwich|pudding|stuffing|soup|salad|sauce|flavored|pie|chip)\b/.test(d)&&! /\b(with|sandwich|pudding|stuffing|soup|salad|sauce|flavored|pie|chip)\b/.test(q))return false;
 const groups=[['raw','cooked'],['fried','roasted','boiled','scrambled','poached','grilled'],['chip','dehydrated','dried'],['rye','whole wheat','white']];
 for(const group of groups){
  const requested=group.filter(term=>new RegExp('\\b'+term+'\\b').test(q));
  const found=group.filter(term=>new RegExp('\\b'+term+'\\b').test(d));
  if(requested.length&&found.some(term=>!requested.includes(term)))return false;
 }
 if(/\bbread\b/.test(q)&&!d.startsWith('bread '))return false;
 if(/\bbanana\b/.test(q)&&/\bpepper/.test(d))return false;
 return true;
}
export function suitableMatches<T extends {description:string}>(query:string,matches:T[]):T[]{
 return matches.filter(match=>suitableFood(query,match.description));
}
