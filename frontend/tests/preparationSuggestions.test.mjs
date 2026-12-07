import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {createRequire} from 'node:module';
import * as matching from '../src/foodMatching.ts';
import * as portions from '../src/standardPortion.ts';
import {formatFoodAmount} from '../src/data.ts';
const require=createRequire(import.meta.url),ts=require('typescript');
const source=ts.transpileModule(fs.readFileSync(new URL('../src/FoodPicker.tsx',import.meta.url),'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,jsx:ts.JsxEmit.ReactJSX}}).outputText;
const settle=()=>new Promise(resolve=>setImmediate(resolve));
test('broccoli alternative requires a click, then retains the entered half cup',async()=>{
 const values=[],dependencies=[],effects=[],calls=[],selections=[];let cursor=0;
 const hooks={useState(initial){const i=cursor++;if(!(i in values))values[i]=initial;return [values[i],v=>values[i]=v];},useEffect(fn,deps){const i=cursor++;if(!dependencies[i]||deps.some((v,j)=>v!==dependencies[i][j]))effects.push(fn);dependencies[i]=deps;}};
 const request=async path=>{calls.push(path);if(path.includes('steamed%20broccoli'))return [{fdc_id:1,description:'Oysters, steamed'}];if(path.includes('broccoli%20cooked'))return [{fdc_id:2,description:'Broccoli, fresh, cooked, no added fat'},{fdc_id:3,description:'Broccoli raab, cooked'}];return {fdc_id:2,description:'Broccoli, fresh, cooked, no added fat',portions:[{id:10,label:'1 cup',amount:1,grams:156}]};};
 const module={exports:{}};
 vm.runInNewContext(source,{module,exports:module.exports,require:n=>n==='react'?hooks:n==='./data'?{api:request,formatFoodAmount}:n==='./foodMatching'?matching:n==='./standardPortion'?portions:require(n)});
 const props={food:{name:'steamed broccoli',quantity:.5,unit:'cups'},index:0,conversation:{nutrition:{},status:'nutrition'},busy:false,onSelection:s=>selections.push(s)};
 const render=()=>{cursor=0;const tree=module.exports.FoodPicker(props);effects.splice(0).forEach(fn=>fn());return tree;};
 const nodes=tree=>!tree||typeof tree!=='object'?[]:Array.isArray(tree)?tree.flatMap(nodes):[tree,...nodes(tree.props?.children)];
 render();await settle();await settle();let tree=render();
 assert.equal(calls.length,2);assert.ok(!calls.some(p=>p==='/foods/2'));
 assert.ok(selections.every(s=>s===null));
 const textContent=node=>typeof node==='string'?node:Array.isArray(node)?node.map(textContent).join(' '):node&&typeof node==='object'?textContent(node.props?.children):'';
 const text=textContent(tree);
 assert.match(text,/No exact preparation match/);
 const option=nodes(tree).find(n=>n.type==='button'&&n.props.children==='Broccoli, fresh, cooked, no added fat');
 assert.ok(option);assert.ok(!nodes(tree).some(n=>n.type==='button'&&n.props.children==='Broccoli raab, cooked'));
 option.props.onClick();await settle();tree=render();
 const selected=selections.at(-1);
 assert.equal(selected.fdc_id,2);assert.equal(selected.portion_id,10);assert.equal(selected.portion_count,.5);
 assert.equal(selected.consumed_quantity,.5);assert.equal(selected.consumed_unit,'cups');
 assert.match(textContent(tree),/You selected a preparation alternative/);
 const other=nodes(tree).find(n=>n.type==='button'&&n.props.children==='Other / food not listed');
 assert.ok(other);other.props.onClick();tree=render();
 assert.equal(selections.at(-1),null);
 assert.match(textContent(tree),/Save now and add missing nutrition later/);
 assert.match(textContent(tree),/0.5 cups/);
 assert.ok(!nodes(tree).some(n=>n.type==='button'&&n.props.children==='Edit amount'));
 assert.equal(calls.filter(p=>p.startsWith('/foods/search')).length,2);
});

test('bread, rice and egg preparation choices include Other',()=>{
 const React=require('react'),{renderToStaticMarkup}=require('react-dom/server');
 const module={exports:{}};
 vm.runInNewContext(source,{module,exports:module.exports,require:n=>n==='./data'?{api:()=>{throw new Error('SSR must not request food');},formatFoodAmount}:n==='./foodMatching'?matching:n==='./standardPortion'?portions:require(n)});
 for(const name of ['bread','rice','eggs']){
  const html=renderToStaticMarkup(React.createElement(module.exports.FoodPicker,{food:{name,quantity:2,unit:'count'},index:0,conversation:{nutrition:{},status:'nutrition'},busy:false}));
  assert.match(html,/>Other<\/button>/,name);
 }
});
