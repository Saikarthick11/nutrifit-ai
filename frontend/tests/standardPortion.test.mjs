import {test} from 'node:test';
import assert from 'node:assert/strict';
import {standardPortion} from '../src/standardPortion.ts';
import {servingOptions} from '../src/standardPortion.ts';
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

test('spoon abbreviations retain honey quantity using the complete listed portion',()=>{
 assert.equal(standardPortion('tsp',[{id:1,amount:1,label:'1 teaspoon',grams:7}])?.id,1);
 assert.equal(standardPortion('tablespoons',[{id:2,amount:1,label:'1 tbsp',grams:21}])?.id,2);
});


test('honey teaspoon uses one third of the listed USDA tablespoon, not an assumed weight',()=>{
 const [p]=servingOptions('teaspoons',[{id:9,amount:1,label:'1 tbsp',grams:21}]);
 assert.equal(p.id,9);assert.equal(p.label,'1 teaspoon');assert.equal(p.grams,7);assert.equal(p.multiplier,1/3);
 assert.equal(standardPortion('teaspoons',[p])?.id,9);
});
test('regular bread serving is preferred over a large thick slice',()=>{
 assert.equal(standardPortion('slices',[{id:1,amount:1,label:'1 large or thick slice',grams:39},{id:2,amount:1,label:'1 medium or regular slice',grams:25}])?.id,2);
});
