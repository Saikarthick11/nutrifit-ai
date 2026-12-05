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
test('common avocado spelling and USDA plural preserve food identity',()=>{
 assert.equal(suitableFood('avacado','Avocados, raw'),true);
 assert.equal(suitableFood('avacado','Avocado oil'),false);
});
test('plain avocado rejects derived products but keeps raw fruit varieties',()=>{
 for(const description of ['Avocado dressing','Oil, avocado','Avocado dip','Sushi roll, avocado','Avocado smoothie','Avocado, for use on a sandwich'])
  assert.equal(suitableFood('avacado',description),false,description);
 for(const description of ['Avocado, raw','Avocados, raw, California','Avocado, Hass, peeled, raw'])
  assert.equal(suitableFood('avacado',description),true,description);
 assert.equal(suitableFood('avocado dressing','Avocado dressing'),true);
 assert.equal(suitableFood('avocado dressing','Avocado oil'),false);
 const matches=suitableMatches('avacado',[{description:'Avocado dressing'},{description:'Avocado, raw'}]);
 assert.equal(matches[0].description,'Avocado, raw');
});

test('plain food screening rejects drinks and processed products without blocking explicit requests',()=>{
 for(const [q,d] of [['apple','Apple juice'],['orange','Orange beverage'],['almond','Almond flour'],['carrot','Carrot cake'],['rice','Rice cereal'],['milk','Milk powder']]) assert.equal(suitableFood(q,d),false,`${q}: ${d}`);
 for(const [q,d] of [['apple','Apples, raw, with skin'],['orange juice','Orange juice, raw'],['almond flour','Almond flour'],['carrot','Carrots, raw']]) assert.equal(suitableFood(q,d),true,`${q}: ${d}`);
});

test('live USDA mixed-product candidates do not become plain foods',()=>{
 for(const [q,d] of [['apple','Apple, candied'],['apple','Apple cider'],['apple','Cobbler, apple'],['apple','Croissants, apple'],['carrot','Carrot, dehydrated'],['carrot','Muffin, carrot'],['orange juice','Babyfood, juice, orange'],['orange juice','Beverages, Orange juice drink']])assert.equal(suitableFood(q,d),false,`${q}: ${d}`);
 assert.equal(suitableFood('dried apple','Apple, dried'),true);
});

test('wider live results preserve whole almonds and ready-to-drink orange juice',()=>{
 for(const d of ['Almond butter','Almond chicken','Almond paste','Almond milk, unsweetened','Yogurt, almond milk','Almonds, honey roasted'])assert.equal(suitableFood('almond',d),false,d);
 for(const d of ['Nuts, almonds','Almonds, unroasted','Almonds, NFS'])assert.equal(suitableFood('almond',d),true,d);
 for(const d of ['Orange Pineapple Juice Blend','Orange, canned, juice pack','Frozen novelties, juice type, orange','Orange juice, frozen concentrate, unsweetened, undiluted','Orange juice, 100%, frozen, not reconstituted'])assert.equal(suitableFood('orange juice',d),false,d);
 assert.equal(suitableFood('orange juice','Orange juice, 100%, NFS'),true);
 assert.equal(suitableFood('orange juice','Orange juice, chilled, includes from concentrate'),true);
});

test('plain honey rejects honey-flavoured dishes and preserves actual honey',()=>{
 for(const d of ['Honey mustard','Cereals, honey nut','Chicken, honey glazed','Honey butter','Honey roasted almonds','Honey syrup'])assert.equal(suitableFood('honey',d),false,d);
 for(const d of ['Honey','Honey, raw','Honey, clover'])assert.equal(suitableFood('honey',d),true,d);
 assert.deepEqual(suitableMatches('honey',[{description:'Honey mustard'},{description:'Honey'}]),[{description:'Honey'}]);
});


test('McFlurry names retain known flavors without substituting another product',()=>{
 const oreo="McDONALD'S, McFLURRY with OREO cookies";
 const candy="McDONALD'S, McFLURRY with M&M'S CANDIES";
 assert.equal(suitableFood('Oreo McFlurry',oreo),true);
 assert.equal(suitableFood("M&M’s McFlurry",candy),true);
 assert.equal(suitableFood('McFlurry',oreo),true);
 assert.equal(suitableFood('McFlurry',candy),true);
 assert.equal(suitableFood('Oreo McFlurry',candy),false);
 assert.equal(suitableFood("Oreo and M&M's McFlurry",oreo),false);
 assert.equal(suitableFood('Oreo McFlurry','Oreo cookies'),false);
 assert.equal(suitableFood('McFlurry','McFlurry cake'),false);
});
