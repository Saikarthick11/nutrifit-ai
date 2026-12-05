export const normalizeFoodName=(value:string)=>value.replace(/\b(?:avacado|avocados|avacados)\b/gi,'avocado');
/** Conservative candidate screening: a search hit is not evidence of food identity. */
export function suitableFood(query:string, description:string):boolean {
 const normalize=(value:string)=>normalizeFoodName(value).toLowerCase().replace(/\b(apples|oranges|pears|carrots|almonds)\b/g,word=>word.slice(0,-1)).replace(/\beggs\b/g,'egg').replace(/hard[- ]boiled/g,'boiled').replace(/whole[- ]wheat/g,'whole wheat').replace(/skinless/g,'meat only').replace(/toast(?:ed)?\b/g,'bread toasted').replace(/roast(?:ed)?\b/g,'roasted').replace(/\bchips\b/g,'chip').replace(/\bbananas\b/g,'banana').replace(/[^a-z0-9]+/g,' ').trim();
 const q=normalize(query), d=normalize(description);
 // Known product names include their mix-ins; do not treat them as plain ice cream.
 const productName=(value:string)=>normalize(value).replace(/\bm m s\b/g,'mms').replace(/\bmcdonald s\b/g,'mcdonalds');
 const productQuery=productName(query), productResult=productName(description);
 if(/^(?:mcdonalds )?(?:(?:oreo|mms) )?mcflurry(?: with (?:oreo(?: cookies)?|mms(?: candies)?))?$/.test(productQuery)){
  const flavor=productResult==='mcdonalds mcflurry with oreo cookies'?'oreo':productResult==='mcdonalds mcflurry with mms candies'?'mms':null;
  if(!flavor)return false;
  const requested=/\boreo\b/.test(productQuery)?'oreo':/\bmms\b/.test(productQuery)?'mms':null;
  return !requested||requested===flavor;
 }
 const tokens=d.split(' ');
 if(q==='honey'&&!tokens.every(t=>['honey','raw','pure','strained','liquid','clover','wildflower','nfs','natural'].includes(t)))return false;
 const required=q.split(' ').filter(t=>!['a','an','the','of','and','plain','some'].includes(t));
 if(!required.length||!required.every(t=>tokens.includes(t)))return false;
 // Keep plain foods separate from mixed dishes and added ingredients.
 const products=['with','sandwich','pudding','stuffing','soup','salad','sauce','flavored','pie','chip','oil','dressing','dip','spread','guacamole','sushi','smoothie','juice','nectar','beverage','drink','jam','jelly','candy','syrup','flour','powder','cereal','cake','cookie','cracker','candied','crisp','cider','cobbler','croissant','muffin','babyfood','glazed','cupcake','dried','dehydrated'];
 const productDescription=d.replace(/\b(beverages|drinks|croissants|muffins|cookies|crackers)\b/g,word=>word.slice(0,-1)).replace(/\bwith (?:skin|peel)\b/g,'');
 if(products.some(term=>productDescription.split(' ').includes(term)&&!q.split(' ').includes(term)))return false;
 // Bare avocado means the fruit. Accept USDA raw-fruit descriptors only.
 if(/^(?:raw |plain )?avocado(?: raw)?$/.test(q)){
  const fruitWords=new Set(['avocado','raw','all','commercial','varieties','california','florida','hass','peeled']);
  if(!tokens.every(token=>fruitWords.has(token)))return false;
 }

 // Plain nuts must stay whole nuts; keyword overlap also finds nut milk and butter.
 if(q==='almond'){
  const nutWords=new Set(['nut','nuts','almond','raw','nfs','unroasted','unsalted','salted','lightly','blanched','roasted','dry']);
  if(!tokens.every(token=>nutWords.has(token)))return false;
 }
 if(q==='orange juice'){
  if(!d.startsWith('orange juice ')||/blend|undiluted|not reconstituted/.test(d))return false;
  if(/frozen/.test(d)&&!/reconstituted/.test(d))return false;
 }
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
