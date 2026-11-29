import {test} from 'node:test';
import assert from 'node:assert/strict';
import {suitableFood,suitableMatches} from '../src/foodMatching.ts';
test('rejects a different food, bread type or preparation',()=>{
 for(const [q,d] of [
 ['rye toast','Bread, whole wheat, toasted'],
 ['fried chicken breast','Chicken, breast, meat only, cooked, roasted'],
 ['banana chips','Bananas, raw'],
 ['raw banana','Peppers, banana, raw'],
 ['whole wheat toast','Bread, whole wheat, with raisins, toasted'],
 ['white rice cooked','Rice, white, uncooked'],
 ['poached egg','Egg, whole, cooked, scrambled'],
 ['apple','Apple pie'],
 ]) {assert.equal(suitableFood(q,d),false,`${q}: ${d}`);}
});
test('retains compatible USDA descriptions and spelling variants',()=>{
 for(const [q,d] of [
 ['rye toast','Bread, rye, toasted'],
 ['whole wheat toast','Bread, whole-wheat, commercially prepared, toasted'],
 ['roasted skinless chicken breast','Chicken, broilers or fryers, breast, meat only, cooked, roasted'],
 ['banana chips','Banana chips'],
 ['raw banana','Bananas, raw'],
 ['white rice cooked','Rice, white, long-grain, cooked'],
 ])assert.equal(suitableFood(q,d),true,`${q}: ${d}`);
});
test('never falls back to the first unsuitable result',()=>{
 assert.deepEqual(suitableMatches('rye toast',[{description:'Bread, whole wheat, toasted'}]),[]);
});
test('egg plural and preparation match USDA singular records',()=>{
 assert.equal(suitableFood('eggs','Egg, whole, cooked, scrambled'),true);
 assert.equal(suitableFood('egg whole cooked hard-boiled','Egg, whole, cooked, hard-boiled'),true);
 assert.equal(suitableFood('egg whole cooked poached','Egg, whole, cooked, fried'),false);
});
