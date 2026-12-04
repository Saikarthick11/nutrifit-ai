import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import * as data from '../src/data.ts';
import * as matching from '../src/foodMatching.ts';
import * as portions from '../src/standardPortion.ts';
import {saveMealDraft,unresolvedFoods} from '../src/mealReviewState.ts';
const require=createRequire(import.meta.url),React=require('react'),{renderToStaticMarkup}=require('react-dom/server'),ts=require('typescript');
const cache={};
function component(name){
 if(cache[name])return cache[name];
 const module={exports:{}};
 const compiled=ts.transpileModule(fs.readFileSync(new URL('../src/'+name+'.tsx',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText;
 vm.runInNewContext(compiled,{module,exports:module.exports,require:n=>n==='./data'?data:n==='./foodMatching'?matching:n==='./standardPortion'?portions:n==='./mealReviewState'?{saveMealDraft,unresolvedFoods}:n.startsWith('./')?component(n.slice(2)):require(n)});
 return cache[name]=module.exports;
}
const c={id:'meal',version:4,status:'nutrition',extraction:{intent:'meal_log',date:'2026-12-03',foods:[{name:'toast',quantity:2,unit:'slices'},{name:'honey',quantity:1,unit:'tsp'}],workouts:[]},nutrition:{}};
const updates={'0':{food_index:0,fdc_id:1,grams:56},'1':{food_index:1,fdc_id:2,portion_id:3,portion_count:1}};
test('food review has one meal save and no per-food confirmation buttons',()=>{
 const {MealReview}=component('MealReview');
 const html=renderToStaticMarkup(React.createElement(MealReview,{conversation:c,onChange:()=>{},onAction:()=>{},busy:false}));
 assert.equal((html.match(/Save meal/g)||[]).length,1);
 assert.doesNotMatch(html,/Use this portion|Confirm portion|Save with nutrition pending|portion-submit/);
 assert.match(html,/Save now and add missing nutrition later/);
});
test('saving a meal stages all portions in version order and confirms once',async()=>{
 const calls=[];let version=4;
 const request=async(path,body)=>{calls.push({path,body});assert.equal(body.version,version);version++;return {...c,version,status:path.endsWith('confirm')?'confirmed':'nutrition'};};
 const saved=await saveMealDraft(c,updates,false,request,()=>{});
 assert.equal(saved.status,'confirmed');assert.equal(calls.length,3);
 assert.equal(calls.filter(x=>x.path.endsWith('/confirm')).length,1);
 assert.deepEqual(calls.slice(0,2).map(x=>x.body.food_index),[0,1]);
 assert.equal(calls[2].body.allow_pending,false);
});
test('unresolved foods require explicit pending choice and never become zero nutrition',async()=>{
 const calls=[];const request=async(path,body)=>{calls.push({path,body});return {...c,version:5};};
 await assert.rejects(saveMealDraft(c,{},false,request,()=>{}),/Review each food/);
 assert.equal(calls.length,0);
 await saveMealDraft(c,{},true,request,()=>{});
 assert.equal(calls.length,1);assert.equal(calls[0].body.allow_pending,true);
});
test('failed nutrition save cannot confirm a partially applied meal',async()=>{
 const calls=[];const request=async(path)=>{calls.push(path);throw new Error('lookup unavailable');};
 await assert.rejects(saveMealDraft(c,updates,false,request,()=>{}),/lookup unavailable/);
 assert.equal(calls.length,1);assert.ok(!calls.some(x=>x.endsWith('/confirm')));
});
test('unfinished edit cannot silently keep old nutrition when choosing pending',async()=>{
 const existing={...c,nutrition:{'0':{fdc_id:1,grams:56}}};
 assert.deepEqual(unresolvedFoods(existing,{'0':null}),[0,1]);
 await assert.rejects(saveMealDraft(existing,{'0':null},true,async()=>{throw new Error('must not call');},()=>{}),/Finish editing/);
});

test('unapplied details block saving an otherwise ready meal',()=>{
 const {MealReview}=component('MealReview');
 const ready={...c,status:'ready',nutrition:{'0':{description:'Toast'},'1':{description:'Honey'}}};
 const html=renderToStaticMarkup(React.createElement(MealReview,{conversation:ready,onChange:()=>{},onAction:()=>{},busy:false,unsavedDetails:true}));
 assert.match(html,/Apply your detail changes before saving/);
 assert.match(html,/<button class="confirm" disabled="">Save meal/);
});
test('combined entries show workout duration and date before saving',()=>{
 const {MealReview}=component('MealReview');
 const mixed={...c,extraction:{...c.extraction,intent:'mixed_log',workouts:[{name:'walking',duration_minutes:30}]}};
 const html=renderToStaticMarkup(React.createElement(MealReview,{conversation:mixed,onChange:()=>{},onAction:()=>{},busy:false}));
 assert.match(html,/Workout review/);
 assert.match(html,/walking/);assert.match(html,/30/);
 assert.match(html,/Save meal &amp; workout/);
});

function renderPreparedPortion({unit='slices',quantity=2,portion='1',count='2',edit=false}={}){
 const detail={fdc_id:10,description:'Whole wheat toast',portions:[{id:1,amount:1,label:'1 regular slice',grams:33}]};
 const states=[false,'toast',[],detail,'',portion,count,false,false,false,'',0,'Whole wheat',edit];
 let cursor=0;
 const hooks={...React,useState:()=>[states[cursor++],()=>{}],useEffect:()=>{}};
 const module={exports:{}};
 const compiled=ts.transpileModule(fs.readFileSync(new URL('../src/FoodPicker.tsx',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText;
 vm.runInNewContext(compiled,{module,exports:module.exports,require:n=>n==='react'?hooks:n==='./data'?data:n==='./foodMatching'?matching:n==='./standardPortion'?portions:require(n)});
 return renderToStaticMarkup(React.createElement(module.exports.FoodPicker,{food:{name:'toast',quantity,unit},index:0,conversation:c,busy:false}));
}
test('known quantity shows a compact amount without asking for servings again',()=>{
 const html=renderPreparedPortion();
 assert.match(html,/2 slices/);assert.match(html,/66/);assert.match(html,/Edit amount/);
 assert.doesNotMatch(html,/Number of servings|Weight \(g\)|Choose a serving size/);
});
test('optional amount editor retains the existing quantity',()=>{
 const html=renderPreparedPortion({edit:true});
 assert.match(html,/Number of servings/);assert.match(html,/value="2"/);
 assert.match(html,/Done editing amount/);
});
test('unmatched household amounts still require portion clarification',()=>{
 const html=renderPreparedPortion({unit:'bowl',quantity:1,portion:'',count:''});
 assert.match(html,/Choose a serving that matches your amount/);
 assert.match(html,/Choose a serving size/);
 assert.doesNotMatch(html,/Done editing amount/);
});
