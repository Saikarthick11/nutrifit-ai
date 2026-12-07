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

/** Broader preparations are explicit suggestions, never exact substitutions. */
const alternativeName=(value:string)=>value.toLowerCase().replace(/[-,]/g,' ').replace(/\bpotatoes\b/g,'potato').replace(/\btomatoes\b/g,'tomato').replace(/\b(carrots|mushrooms|lentils|chickpeas|peas|beans)\b/g,w=>w.slice(0,-1)).replace(/\s+/g,' ').trim();
function alternativeRule(query:string):{base:string;family:string}|null {
 const name=alternativeName(query);
 // Never relax raw, fried, breaded, added-fat or mixed-dish requests.
 if(/\b(raw|fried|breaded|butter|oil|sauce|with|and)\b/.test(name))return null;
 if(!/\b(steamed|grilled|roasted|baked|boiled|poached)\b/.test(name))return null;
 const base=name.replace(/\b(steamed|grilled|roasted|baked|boiled|poached|cooked)\b/g,'').replace(/\s+/g,' ').trim();
 const families:{[family:string]:RegExp}={
  vegetable:/^(broccoli|cauliflower|carrot|green bean|pea|spinach|asparagus|zucchini|cabbage|brussels sprouts|mushroom|bell pepper|tomato)$/,
  potato:/^(potato|sweet potato)$/,
  grain:/^((?:white |brown |wild )?rice|quinoa|oatmeal|oats|(?:whole wheat )?pasta|spaghetti)$/,
  legume:/^(lentil|chickpea|(?:black |kidney |pinto |navy )bean)$/,
  poultry:/^(?:(?:skinless|boneless) )?(?:chicken|turkey)(?: breast| thigh)?$/,
  fish:/^(salmon|atlantic salmon|sockeye salmon|tilapia|cod|tuna|trout|shrimp)$/,
 };
 const family=Object.keys(families).find(key=>families[key].test(base));
 return family?{base,family}:null;
}
export function preparationAlternativeQuery(query:string):string|null {
 const rule=alternativeRule(query);
 return rule?rule.base+' cooked':null;
}
export function preparationAlternatives<T extends {description:string}>(query:string,matches:T[]):T[]{
 const rule=alternativeRule(query);
 if(!rule)return [];
 const common='cooked fresh frozen boiled steamed roasted baked grilled poached drained without salt no added fat chopped spears florets cut sliced pieces whole leaves edible portion solids liquid water unsalted';
 const extras:{[family:string]:string}={
  vegetable:'',potato:'flesh skin peeled unpeeled in',
  grain:'grain long medium short enriched unenriched regular instant parboiled dry heat',
  legume:'mature seeds canned',
  poultry:'broilers or fryers meat only skin boneless bone skinless light dark',
  fish:'fish crustaceans mixed species farmed wild eastern western northern southern pacific atlantic sockeye coho rainbow dry moist heat',
 };
 const descriptors=new Set((common+' '+extras[rule.family]+' '+rule.base.replace(/skinless/g,'meat only')).split(' '));
 // USDA uses plural food names and different word order; preserve every identity qualifier.
 return matches.filter(match=>{
  const description=alternativeName(match.description);
  const base=rule.base.replace(/skinless/g,'meat only');
  if(!suitableFood(base+' cooked',description))return false;
  if(/\b(raw|fried|breaded|oil|butter|margarine|cheese|cream|sauce|soup|restaurant|ingredient)\b/.test(description)||/\bfat added\b/.test(description))return false;
  if(!description.split(/[^a-z]+/).filter(Boolean).every(word=>descriptors.has(word)))return false;
  if(rule.family==='potato'&&!base.includes('sweet')&&description.includes('sweet'))return false;
  if(rule.family==='potato'&&/\bskin\b/.test(description)&&!/\bflesh\b|\bwithout skin\b/.test(description))return false;
  if(rule.family==='poultry'&&/\bskin only\b/.test(description))return false;
  return !suitableFood(query,match.description);
 });
}
