import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import * as data from '../src/data.ts';
const require=createRequire(import.meta.url);
const React=require('react');
const {renderToStaticMarkup}=require('react-dom/server');
const ts=require('typescript');
const compiled=ts.transpileModule(fs.readFileSync(new URL('../src/DraftDetails.tsx',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText;
const module={exports:{}};
vm.runInNewContext(compiled,{module,exports:module.exports,require:name=>name==='./data'?data:require(name)});
const {DraftDetails}=module.exports;
const base={id:'test',version:0,mode:'baseline',status:'ready',extraction:{intent:'workout_log',date:'2026-12-03',foods:[],workouts:[{name:'walking',duration_minutes:30}]},nutrition:{}};
const render=(c,props={})=>renderToStaticMarkup(React.createElement(DraftDetails,{conversation:c,today:'2026-12-03',busy:false,onSubmit:()=>{},...props}));
test('complete walking entry keeps editor closed and uses activity language',()=>{
 const html=render(base);
 assert.match(html,/<summary>Edit workout<\/summary>/);
 assert.doesNotMatch(html,/<details[^>]*\sopen(?:[ =])/);
 assert.match(html,/value="30"/);
 assert.doesNotMatch(html,/serving|grams|occasion|Notes \(optional\)|<label>Meal/);
});
test('missing workout duration opens editor without inventing minutes',()=>{
 const html=render({...base,status:'draft',extraction:{...base.extraction,workouts:[{name:'walking',duration_minutes:null}]}});
 assert.match(html,/<details[^>]*open=""/);
 assert.match(html,/Complete your workout/);
 assert.match(html,/value=""/);
 assert.doesNotMatch(html,/serving|grams|<label>Meal/);
});
test('dish suggests serving while retaining explicit yesterday and lunch',()=>{
 const html=render({...base,status:'draft',extraction:{intent:'meal_log',date:'2026-12-02',meal_type:'lunch',notes:'Panda Express',foods:[{name:'kung pao chicken',quantity:null,unit:null}],workouts:[]}});
 assert.match(html,/value="serving" selected=""/);
 assert.match(html,/value="lunch" selected=""/);
 assert.match(html,/value="2026-12-02"/);
 assert.match(html,/Panda Express/);
});
test('explicit meal quantity and grams survive review unchanged',()=>{
 const html=render({...base,status:'draft',extraction:{intent:'meal_log',date:null,foods:[{name:'rice',quantity:150,unit:'grams'}],workouts:[]}});
 assert.match(html,/value="150"/);
 assert.match(html,/value="grams" selected=""/);
 assert.match(html,/value="2026-12-03"/);
});

test('missing measured weight stays empty instead of inventing one gram',()=>{
 const html=render({...base,status:'draft',extraction:{intent:'meal_log',date:'2026-12-03',foods:[{name:'rice',quantity:null,unit:'grams'}],workouts:[]}});
 assert.match(html,/value="grams" selected=""/);
 assert.match(html,/type="number"[^>]*value=""/);
});

const meal={...base,extraction:{intent:'meal_log',date:'2026-12-03',foods:[{name:'rice',quantity:150,unit:'grams'}],workouts:[],notes:'Lunch at work'}};
test('pending draft edits refer to the visible Review meal action',()=>{
 const html=render({...meal,status:'draft'},{hasUnsavedChanges:true});
 assert.match(html,/Changes to review/);
 assert.match(html,/Select Review meal to continue/);
 assert.doesNotMatch(html,/Select Apply changes/);
});
test('ready entry edits refer to Apply changes and unchanged entries have no notice',()=>{
 const html=render(meal,{hasUnsavedChanges:true});
 assert.match(html,/Apply your changes before saving/);
 assert.match(html,/>Apply changes<\/button>/);
 assert.doesNotMatch(render(meal),/Changes to review|detail-edited-tag/);
});
test('notes field retains an accessible label and existing note',()=>{
 const html=render(meal);
 assert.match(html,/<textarea[^>]*aria-label="Notes \(optional\)"[^>]*>Lunch at work<\/textarea>/);
});
