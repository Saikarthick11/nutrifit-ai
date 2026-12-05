import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import * as data from '../src/data.ts';
const require=createRequire(import.meta.url),React=require('react'),{renderToStaticMarkup}=require('react-dom/server'),ts=require('typescript');
const module={exports:{}};
vm.runInNewContext(ts.transpileModule(fs.readFileSync(new URL('../src/WorkoutSummary.tsx',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText,{module,exports:module.exports,require:n=>n==='./data'?data:require(n)});
const {WorkoutSummary}=module.exports;
const entry=(id,day,name,minutes,intent='workout_log')=>({id,date:day,extraction:{intent,foods:[],workouts:[{name,duration_minutes:minutes}]},nutrition:{}});
const records=[entry('1','2026-12-01','weight lifting',20),entry('2','2026-12-01','strength training',15),entry('3','2026-12-03','running',30,'mixed_log')];
const render=props=>renderToStaticMarkup(React.createElement(WorkoutSummary,{entries:records,period:'Selected week',...props}));
test('summary groups aliases, counts unique days, and includes combined entries',()=>{
 const s=data.workoutSummary(records);
 assert.equal(s.count,3);assert.equal(s.days,2);assert.equal(s.minutes,65);
 assert.equal(s.activities.find(a=>a.name==='weight training').minutes,35);
 assert.equal(s.activities.length,2);
});
test('workout summary shows weekdays, dates and duration on the dashboard',()=>{
 const html=render({});assert.match(html,/Tuesday, Dec 1/);assert.match(html,/Thursday, Dec 3/);
 assert.match(html,/20 min/);assert.match(html,/minutes logged/);assert.match(html,/Your workouts/);
});
test('missing durations remain unavailable rather than appearing as zero minutes',()=>{
 const html=render({entries:[entry('1','2026-12-01','running',null)]});
 assert.match(html,/Duration unavailable/);assert.match(html,/known minutes/);assert.doesNotMatch(html,/>0 min</);
});
test('loading, errors and no-workout states stay distinct',()=>{
 assert.match(render({loading:true}),/Loading your activity/);
 assert.match(render({error:'Unable to load'}),/role="alert"/);
 assert.match(render({entries:[]}),/No workouts logged for this period/);
 assert.doesNotMatch(render({error:'Unable to load'}),/No workouts logged/);
});
