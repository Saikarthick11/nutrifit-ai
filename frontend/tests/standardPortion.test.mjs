import {test} from 'node:test';
import assert from 'node:assert/strict';
import {standardPortion} from '../src/standardPortion.ts';
const regular={id:1,amount:1,label:'1 medium or regular slice',grams:33};
test('three slices retain quantity using the regular USDA serving',()=>{
 const p=standardPortion('slices',[{id:2,amount:1,label:'1 thin slice',grams:20},regular]);
 assert.equal(p.id,1);assert.equal(3/p.amount*p.grams,99);
});
test('does not guess a serving for counts or ambiguous sizes',()=>{
 assert.equal(standardPortion('count',[regular]),undefined);
 assert.equal(standardPortion('cups',[regular]),undefined);
 assert.equal(standardPortion('slices',[{...regular,label:'thin slice'},{...regular,id:2,label:'thick slice'}]),undefined);
});
test('multi-unit serving retains the entered amount',()=>{
 const p=standardPortion('slices',[{...regular,amount:2,grams:66}]);
 assert.equal(3/p.amount*p.grams,99);
});
test('egg count uses a labelled USDA egg size, never a cup',()=>{
 const p=standardPortion('egg',[{id:3,amount:1,label:'1 cup',grams:200},{id:4,amount:1,label:'1 large',grams:50}]);
 assert.equal(p.id,4);assert.equal(2/p.amount*p.grams,100);
 assert.equal(standardPortion('egg',[{id:3,amount:1,label:'1 cup',grams:200}]),undefined);
});

test('FNDDS explicit label amount works when amount field is absent',()=>{
 const p=standardPortion('slices',[{id:1,label:'1 medium or regular slice',grams:33}]);
 assert.equal(p.amount,1);
 assert.equal(2/p.amount*p.grams,66);
 assert.equal(standardPortion('slices',[{id:2,label:'regular slice',grams:33}]),undefined);
});
