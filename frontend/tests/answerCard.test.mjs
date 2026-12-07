import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),React=require('react'),{renderToStaticMarkup}=require('react-dom/server'),ts=require('typescript');
const module={exports:{}};
vm.runInNewContext(ts.transpileModule(fs.readFileSync(new URL('../src/AnswerCard.tsx',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText,{module,exports:module.exports,require});
const render=text=>renderToStaticMarkup(React.createElement(module.exports.AnswerCard,{text}));
const dates='2026-11-30 to 2026-12-06';
test('workout answers show prominent totals and readable dated activities',()=>{
 const html=render(dates+'\nActivities: weight training.\n2 recorded workout(s), 75 minutes total.\nLogged on 2 day(s).\nMonday, 2026-11-30: weight training, 35 minutes.\nThursday, 2026-12-03: weight training, 40 minutes.\nBased on confirmed entries. Days without logs do not establish rest days.');
 assert.match(html,/<h3>Weight Training<\/h3>/);assert.match(html,/<strong>75<\/strong>/);
 assert.match(html,/Mon, Nov 30/);assert.match(html,/Thu, Dec 3/);assert.match(html,/35 min/);assert.match(html,/40 min/);
 assert.doesNotMatch(html,/recorded workout\(s\)|Logged on 2 day\(s\)/);
 assert.match(html,/<details[^>]*><summary>About these totals/);
 assert.match(html,/Days without logs do not establish rest days/);
});
test('meal labels do not force unformatted text; requested nutrients remain visible',()=>{
 const html=render('2026-12-06 to 2026-12-06 · Lunch\n1 saved meal(s).\n2026-12-06 · Lunch: 150 grams chicken, 0.5 cups broccoli.\nNote: Packed lunch.\nProtein: 48.651 g recorded.\nMeals logged on 1 of 1 days. Unlogged days do not mean zero intake.');
 assert.match(html,/Lunch summary/);assert.match(html,/48.7/);assert.match(html,/150 grams chicken, 0.5 cups broccoli/);
 assert.match(html,/Meal note/);assert.match(html,/Packed lunch/);assert.match(html,/Meals saved on 1 of 1 days/);
});
test('partial and unavailable values retain their uncertainty',()=>{
 const partial=render(dates+'\nActivities: running.\n2 recorded workout(s), 25 known minutes total.\nLogged on 1 day(s).\nFriday, 2026-12-04: running, 25 minutes (partial).\nDuration missing for 1 logged workout(s); totals are incomplete.');
 assert.match(partial,/known minutes/);assert.match(partial,/partial/);assert.match(partial,/incomplete/);
 const unknown=render(dates+'\n1 recorded workout(s), duration unavailable.\nLogged on 1 day(s).\nFriday, 2026-12-04: running, duration unavailable.');
 assert.match(unknown,/Duration unknown/);assert.match(unknown,/duration unavailable/);assert.doesNotMatch(unknown,/>0<\/strong>/);
 const nutrition=render(dates+'\nProtein: 125.55 g recorded (partial: 1 food(s) missing this value).\nCarbs: nutrition unavailable for logged foods; not zero intake.');
 assert.doesNotMatch(nutrition,/incomplete nutrition|Missing values/);assert.equal((nutrition.match(/Some nutrition values are missing/g)||[]).length,1);assert.match(nutrition,/Available total/);assert.match(nutrition,/1 food missing this value/);assert.match(nutrition,/nutrition unavailable/);
});
test('highest day supports ties and incomplete rankings',()=>{
 const html=render(dates+'\nHighest recorded protein: 150.25 g on 2026-12-02, 2026-12-04.\nSome protein values are missing, so this ranking is incomplete.');
 assert.match(html,/Highest protein day/);assert.match(html,/150.3/);assert.match(html,/Wed, Dec 2/);assert.match(html,/Fri, Dec 4/);assert.match(html,/ranking is incomplete/);
});
test('comparisons keep both periods and known totals',()=>{
 const html=render(dates+'\nProtein: 1200 g recorded.\nMeals logged on 7 of 7 days. Unlogged days do not mean zero intake.\n\nPrevious period\n2026-11-23 to 2026-11-29\nProtein: 1000 g recorded.');
 assert.match(html,/Protein comparison/);assert.match(html,/1,200/);assert.match(html,/1,000/);assert.match(html,/Selected period/);assert.match(html,/Previous period/);
});
test('empty results and unfamiliar responses are retained without invented values or HTML',()=>{
 assert.match(render(dates+'\nNo matching workouts logged in this date range.'),/No matching workouts/);
 const html=render('Try a different question. <script>unsafe</script>');
 assert.match(html,/Try a different question/);assert.doesNotMatch(html,/<script>/);assert.match(html,/&lt;script&gt;/);
});

test('combined weekly summary keeps a general heading and readable coverage',()=>{
 const html=render(dates+'\n7 recorded workout(s), 230 minutes total.\n34 meals across 7 logged day(s).\nProtein: 1317.1 g recorded.');
 assert.match(html,/Your journal summary/);assert.match(html,/34 meals across 7 logged days/);assert.match(html,/two-stats/);
});
