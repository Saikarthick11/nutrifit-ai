// Execute the actual FoodPicker mount effect with deterministic API/hook doubles.
// Measures initial suggestions only, not user confirmation or live USDA retrieval.
import fs from 'node:fs';
import {formatFoodAmount} from '../frontend/src/data.ts';
import vm from 'node:vm';
import {createRequire} from 'node:module';
const require=createRequire(new URL('../frontend/package.json',import.meta.url));
const ts=require('typescript');
const src=fs.readFileSync(new URL('../frontend/src/FoodPicker.tsx',import.meta.url),'utf8');
const compiled=ts.transpileModule(src,{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText;
const helperModule={exports:{}};
vm.runInNewContext(ts.transpileModule(fs.readFileSync(new URL('../frontend/src/foodMatching.ts',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,{exports:helperModule.exports,module:helperModule});
const portionModule={exports:{}};
vm.runInNewContext(ts.transpileModule(fs.readFileSync(new URL('../frontend/src/standardPortion.ts',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,{exports:portionModule.exports,module:portionModule});
const cases=JSON.parse(fs.readFileSync(new URL('./datasets/v2_prepared/food_matching_20.json',import.meta.url)));
const rows=[];
for(const c of cases){
 let requested=null;const effects=[];const module={exports:{}};
 const foodName=c.query.replace(/^(I ate |Find a match for |For my meal I had |Please match |My food was )/,'');
 const fakeReact={useState:x=>[typeof x==='function'?x():x,()=>{}],useEffect:fn=>effects.push(fn)};
 const api=async path=>{if(path.startsWith('/foods/search'))return c.candidates;requested=Number(path.split('/').at(-1));return {fdc_id:requested,description:c.candidates.find(x=>x.fdc_id===requested)?.description,portions:[]};};
 vm.runInNewContext(compiled,{exports:module.exports,module,require:name=>name==='react'?fakeReact:name==='./data'?{api,formatFoodAmount}:name==='./foodMatching'?helperModule.exports:name==='./standardPortion'?portionModule.exports:require(name),console});
 module.exports.FoodPicker({food:{name:foodName,quantity:1,unit:'count'},index:0,conversation:{nutrition:{},status:'nutrition'},onChange:()=>{},onAction:()=>{},busy:false});
 for(const effect of effects)effect();
 await new Promise(resolve=>setImmediate(resolve));
 rows.push({id:c.id,action:requested===null?'abstain':'select',fdc_id:requested,scope:'Actual mount-effect suggestion. No suggestion while asking rice/bread type counted as abstention; no claim user confirmed it.'});
}
fs.writeFileSync(process.argv[2]??new URL('./results/dec01_matching_predictions.json',import.meta.url),JSON.stringify(rows,null,2)+'\n');console.log(`Collected ${rows.length} FoodPicker suggestion results`);
