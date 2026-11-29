"""Build synthetic evaluation material without calling or scoring an extractor."""
import json,hashlib,calendar
from pathlib import Path
from datetime import date,timedelta
from copy import deepcopy
BASE=Path(__file__).parent;OUT=BASE/'datasets/v2_prepared'
def frame(intent='meal_log',foods=None,workouts=None,day=None,end=None):
 return dict(intent=intent,foods=foods or [],workouts=workouts or [],date=str(day) if day else None,end_date=str(end) if end else None)
def food(name,q=None,u=None):return dict(name=name,quantity=q,unit=u)
def work(name,t=None):return dict(name=name,duration_minutes=t)
def write(name,data): (OUT/name).write_text(json.dumps(data,indent=2)+'\n')
cases=[]
def add(family,v,category,text,initial,answers=None,final=None):
 cases.append(dict(id=f'v2_{family}_{v}',family_id=family,category=category,split='prepared_validation',reference_date=str(date(2026,11,25)+timedelta(days=v)),text=text,initial_expected=initial,answers=answers or {},expected=final or deepcopy(initial),review_status='schema_and_consistency_checked_not_human_validated',provenance='Synthetic cases and targets authored with model assistance; no independent human labels.',label_note='Only explicit evidence; preserve preparation, quantities and event dates. See protocol.'))
for v in range(5):
 d=date(2026,11,25)+timedelta(days=v);q=110+v*15;n=v+2
 meals=[('dish','chicken fried rice','grams',q),('preparation','grilled tofu','grams',q),('liquid','orange juice','milliliters',q),('spoon','peanut butter','tablespoons',n),('fraction','cooked lentils','cups',.5+v*.25),('qualified','vegetable soup','small bowls',n),('count','pear','count',n),('two_foods','toast','slices',n),('article','muffin','count',1),('explicit_date','plain yogurt','grams',q)]
 for family,name,unit,amount in meals:
  f=[food(name,amount,unit)];day=d
  if family=='two_foods':f.append(food('eggs',n+1,'count'));text=f'For my meal today I finished {n} slices of toast plus {n+1} eggs.'
  elif family=='article':text=f'For my { ["breakfast","lunch","snack","dinner","afternoon snack"][v]} today I finished a muffin.'
  elif family=='explicit_date':day=d-timedelta(days=3);text=f'My log for {day}: I consumed {q} grams of plain yogurt.'
  elif family=='count':text=f'My snack today consisted of {n} pears.'
  else:text=f'Please record what I consumed today: {amount:g} {unit} of {name}.'
  add('meal_'+family,v,'complete_meal',text,frame(foods=f,day=day))
 for family in ['quantity','unit','date','two_quantities','duration_mix','unknown_amount','missing_name','missing_both']:
  ans={};final=None
  if family=='quantity':text=f'For { ["breakfast","lunch","dinner","a snack","supper"][v]} today I consumed cooked lentils.';e=frame(foods=[food('cooked lentils')],day=d);ans={'foods.0.quantity':f'{q} grams','foods.0.unit':'grams'};final=frame(foods=[food('cooked lentils',q,'grams')],day=d)
  elif family=='unit':text=f'My meal today included {q} of grilled tofu; the unit is missing from my note.';e=frame(foods=[food('grilled tofu',q)],day=d);ans={'foods.0.unit':'grams'};final=frame(foods=[food('grilled tofu',q,'grams')],day=d)
  elif family=='date':text=f'I finished {q} grams of boiled potatoes; please log that.';e=frame(foods=[food('boiled potatoes',q,'grams')]);ans={'date':'yesterday'};final=frame(foods=e['foods'],day=d-timedelta(days=1))
  elif family=='two_quantities':text=f'For { ["breakfast","lunch","dinner","my meal","supper"][v]} today I had slices of toast and eggs; I have not given the amounts.';e=frame(foods=[food('toast',None,'slices'),food('eggs',None,'count')],day=d);ans={'foods.0.quantity':f'{n} slices','foods.1.quantity':str(n+1)};final=frame(foods=[food('toast',n,'slices'),food('eggs',n+1,'count')],day=d)
  elif family=='duration_mix':text=f'Today I ate {n} eggs and went walking, but have not said how long.';e=frame('mixed_log',[food('eggs',n,'count')],[work('walking')],d);ans={'workouts.0.duration_minutes':f'{n*10} minutes'};final=frame('mixed_log',e['foods'],[work('walking',n*10)],d)
  elif family=='unknown_amount':text=f'I ate cooked lentils at { ["breakfast","lunch","dinner","snack time","supper"][v]} today but do not remember the amount.';e=frame(foods=[food('cooked lentils')],day=d)
  elif family=='missing_name':text=f'I ate something at { ["breakfast","lunch","dinner","snack time","supper"][v]} today but cannot name the food.';e=frame(day=d)
  else:text=f'I consumed grilled tofu at { ["breakfast","lunch","dinner","snack time","supper"][v]}; I have not given a date or quantity.';e=frame(foods=[food('grilled tofu')]);ans={'foods.0.quantity':f'{q} grams','foods.0.unit':'grams','date':'today'};final=frame(foods=[food('grilled tofu',q,'grams')],day=d)
  add('missing_'+family,v,'missing_meal',text,e,ans,final)
 for family in ['hours','seconds','two_activities','missing_duration','distance_only','fraction_minutes','past_date','unknown_date']:
  ans={};final=None;day=d
  if family=='hours':text=f'Today I jogged for 1 hour and {n} minutes.';ws=[work('jogging',60+n)]
  elif family=='seconds':text=f'I did rowing for {n*90} seconds today.';ws=[work('rowing',n*1.5)]
  elif family=='two_activities':text=f'Today I cycled for {n*10} minutes and swam for {n*5} minutes.';ws=[work('cycling',n*10),work('swimming',n*5)]
  elif family=='missing_duration':text=f'I went swimming today at { ["dawn","noon","sunrise","lunchtime","sunset"][v]}; I have not given the duration.';ws=[work('swimming')];ans={'workouts.0.duration_minutes':f'{n*10} minutes'};final=frame('workout_log',workouts=[work('swimming',n*10)],day=d)
  elif family=='distance_only':text=f'I ran {n} kilometers today, but did not record the time.';ws=[work('running')]
  elif family=='fraction_minutes':text=f'My dancing session today lasted {n+0.5} minutes.';ws=[work('dancing',n+.5)]
  elif family=='past_date':day=d-timedelta(days=2);text=f'On {day}, my hiking session lasted {n*15} minutes.';ws=[work('hiking',n*15)]
  else:day=None;text=f'I finished {n*10} minutes of weight training; the date is not in my note.';ws=[work('weight training',n*10)];ans={'date':'yesterday'};final=frame('workout_log',workouts=ws,day=d-timedelta(days=1))
  add('workout_'+family,v,'workout',text,frame('workout_log',workouts=ws,day=day),ans,final)
 for family in ['this_week','last_week','seven_days','explicit_range','month','no_dates']:
  mon=d-timedelta(days=d.weekday());ans={};final=None
  if family=='this_week':a,b=mon,d;text=f'Show this week’s nutrition records through today, {d}.'
  elif family=='last_week':a,b=mon-timedelta(days=7),mon-timedelta(days=1);text=f'As of {d}, show my nutrition records for last week.'
  elif family=='seven_days':a,b=d-timedelta(days=6),d;text=f'As of today ({d}), retrieve my nutrition for the last seven days including today.'
  elif family=='explicit_range':a,b=d-timedelta(days=10),d-timedelta(days=7);text=f'Retrieve logged nutrition from {a} through {b}, inclusive.'
  elif family=='month':a,b=d.replace(day=1),d;text=f'Show nutrition this month so far, ending today ({d}).'
  else:a=b=None;text=f'Please show my { ["calorie","protein","carbohydrate","fat","nutrition"][v]} history; I will supply the dates next.';ans={'date':'2026-11-10','end_date':'2026-11-12'};final=frame('history',day=date(2026,11,10),end=date(2026,11,12))
  add('history_'+family,v,'history',text,frame('history',day=a,end=b),ans,final)
 for family in ['negation','future','advice','correction','repetition','mixed_dates']:
  e=frame('unknown')
  if family=='negation':text=f'I did not eat the {n} eggs today.'
  elif family=='future':text=f'Tomorrow I plan to eat {n} eggs.'
  elif family=='advice':text=f'Should I eat {n} eggs per day?'
  elif family=='correction':text=f'I ate {n} eggs today; correction, it was {n+1} eggs.';e=frame(foods=[food('eggs',n+1,'count')],day=d)
  elif family=='repetition':text=f'Today I ate {n} eggs at breakfast and {n+1} eggs at lunch.';e=frame(foods=[food('eggs',n,'count'),food('eggs',n+1,'count')],day=d)
  else:text=f'I ate {n} eggs yesterday and walked for {n*10} minutes today.'
  add('challenge_'+family,v,'challenge',text,e)
 for family in ['same_day','two_foods']:
  fs=[food('eggs',n,'count')];text=f'On {d}, I ate {n} eggs and walked for {n*10} minutes.'
  if family=='two_foods':fs.append(food('toast',n,'slices'));text=f'On {d}, I ate {n} eggs plus {n} slices of toast and cycled for {n*10} minutes.'
  add('mixed_'+family,v,'mixed',text,frame('mixed_log',fs,[work('walking' if family=='same_day' else 'cycling',n*10)],d))
write('extraction_200.json',cases)
# Dialogue targets are explicit complete drafts after each turn.
dialogues=[]
for v in range(3):
 d=date(2026,11,25)+timedelta(days=v);n=v+2;q=100+v*25
 def meal(fs,day=d):return frame(foods=fs,day=day)
 def workout(t,day=d):return frame('workout_log',workouts=[work('walking',t)],day=day)
 specifications=[
 ('food_quantity',[(f'I ate eggs today at {8+v} am.',meal([food('eggs',None,'count')])),(str(n),meal([food('eggs',n,'count')]))]),
 ('food_unit',[(f'I ate {q} of rice today.',meal([food('rice',q)])),('grams',meal([food('rice',q,'grams')]))]),
 ('food_date',[(f'I ate {n} eggs.',meal([food('eggs',n,'count')],None)),('yesterday',meal([food('eggs',n,'count')],d-timedelta(days=1)))]),
 ('duration',[(f'I walked today at {8+v} am.',workout(None)),(f'{n*10} minutes',workout(n*10))]),
 ('mixed_duration',[(f'I ate {n} eggs and walked today.',frame('mixed_log',[food('eggs',n,'count')],[work('walking')],d)),(f'{n*10} minutes',frame('mixed_log',[food('eggs',n,'count')],[work('walking',n*10)],d))]),
 ('food_correction',[(f'I ate {n} eggs today.',meal([food('eggs',n,'count')])),(f'Actually, I ate {n+1} eggs.',meal([food('eggs',n+1,'count')]))]),
 ('date_correction',[(f'I ate {n} eggs today.',meal([food('eggs',n,'count')])),('Correction: that meal was yesterday.',meal([food('eggs',n,'count')],d-timedelta(days=1)))]),
 ('portion_correction',[(f'I ate {q} grams of rice today.',meal([food('rice',q,'grams')])),('Actually, I ate half that amount of rice.',meal([food('rice',q/2,'grams')]))]),
 ('replace_food',[(f'I ate {n} apples today.',meal([food('apple',n,'count')])),(f'It was {n} bananas instead of apples.',meal([food('banana',n,'count')]))]),
 ('add_food',[(f'I ate {n} eggs today.',meal([food('eggs',n,'count')])),(f'Add {n} slices of toast to that meal.',meal([food('eggs',n,'count'),food('toast',n,'slices')]))]),
 ('remove_food',[(f'I ate {n} eggs and {n} slices of toast today.',meal([food('eggs',n,'count'),food('toast',n,'slices')])),('Remove the toast; I only ate the eggs.',meal([food('eggs',n,'count')]))]),
 ('preserve_first_food',[(f'I ate {n} slices of toast and eggs today.',meal([food('toast',n,'slices'),food('eggs',None,'count')])),(str(n+1),meal([food('toast',n,'slices'),food('eggs',n+1,'count')]))]),
 ('quantity_and_unit',[(f'I ate rice today at {12+v} pm.',meal([food('rice')])),(f'{q} grams',meal([food('rice',q,'grams')]))]),
 ('help_preserves_draft',[(f'I ate eggs today at {9+v} am.',meal([food('eggs',None,'count')])),('What do you mean?',meal([food('eggs',None,'count')])),(str(n),meal([food('eggs',n,'count')]))]),
 ('history_bounds',[(f'Show my { ["nutrition","protein","calorie"][v]} history.',frame('history')),('2026-11-10',frame('history',day=date(2026,11,10))),('2026-11-12',frame('history',day=date(2026,11,10),end=date(2026,11,12)))]),
 ('history_range_correction',[(f'Show nutrition from 2026-11-{10+v} to 2026-11-20.',frame('history',day=date(2026,11,10+v),end=date(2026,11,20))),('Change the end date to 2026-11-21.',frame('history',day=date(2026,11,10+v),end=date(2026,11,21)))]),
 ('duration_correction',[(f'I walked for {n*10} minutes today.',workout(n*10)),(f'Actually, the walking lasted {n*5} minutes.',workout(n*5))]),
 ('unit_correction',[(f'I ate {n} grams of rice today.',meal([food('rice',n,'grams')])),('The unit was cups, not grams; keep the number.',meal([food('rice',n,'cups')]))]),
 ('workout_date',[(f'I walked for {n*10} minutes.',workout(n*10,None)),('yesterday',workout(n*10,d-timedelta(days=1)))]),
 ('mixed_food_correction',[(f'I ate {n} eggs and walked for 20 minutes today.',frame('mixed_log',[food('eggs',n,'count')],[work('walking',20)],d)),(f'Correction: the meal had {n+1} eggs.',frame('mixed_log',[food('eggs',n+1,'count')],[work('walking',20)],d))])]
 for family,turns in specifications:
  dialogues.append(dict(id=f'dialogue_{family}_{v}',family_id=family,reference_date=str(d),turns=[dict(text=t,expected=e) for t,e in turns],provenance='Synthetic model-authored dialogue; three variants per scenario; not human-observed.'))
write('dialogues_60.json',dialogues)
# Match candidates are copied from saved live USDA responses, not invented IDs.
sources=json.loads((BASE/'checkpoint_completion/usda_search.json').read_text())
groups={r['query']:r['matches'] for r in sources if r.get('matches')}
matchcases=[]
for group,query,expected in [('bread whole wheat toasted','whole wheat toast',2707710),('bananas raw','raw banana',2709224),('chicken breast meat only cooked roasted','roasted skinless chicken breast',171477)]:
 candidates=groups[group]
 for i,prefix in enumerate(['I ate ','Find a match for ','For my meal I had ','Please match ','My food was ']):
  matchcases.append(dict(id=f'match_{expected}_{i}',query=prefix+query,candidates=candidates,acceptable_ids=([2707710,172689,172691] if expected==2707710 else [2709224,173944] if expected==2709224 else [expected]),expected_action='select',rationale='Accept compatible generic descriptions, including alternate USDA datasets; reject extra ingredients or conflicting preparation. User portion confirmation still required.'))
for i,(query,group) in enumerate([('rye toast','bread whole wheat toasted'),('fried chicken breast','chicken breast meat only cooked roasted'),('banana chips','bananas raw'),('brown rice','bananas raw'),('rice','bread whole wheat toasted')]):
 candidates=groups[group]
 # Explicit no-match sets exclude any plausible preparation match.
 if query=='fried chicken breast':candidates=[x for x in candidates if 'fried' not in x['description'].lower()]
 matchcases.append(dict(id=f'abstain_{i}',query=query,candidates=candidates,acceptable_ids=[],expected_action='abstain',rationale='No supplied candidate matches the requested food/preparation. Do not choose the nearest unrelated result.'))
write('food_matching_20.json',matchcases)
# Summary fixtures use invented records and independent arithmetic, not USDA nutrient claims.
summary=[]
for v in range(4):
 d=date(2026,11,25)+timedelta(days=v);a=d-timedelta(days=1)
 records=[dict(id='a',date=str(a),confirmed=True,calories=100+v,protein=10+v,minutes=0),dict(id='b',date=str(d),confirmed=True,calories=200+v,protein=20+v,minutes=30+v),dict(id='draft',date=str(d),confirmed=False,calories=999,protein=99,minutes=99),dict(id='outside',date=str(a-timedelta(days=1)),confirmed=True,calories=888,protein=88,minutes=88)]
 for topic in ['calories','protein','workouts','empty','pending']:
  rs=deepcopy(records);start=str(a);end=str(d);field={'calories':'calories','protein':'protein','workouts':'minutes','empty':'calories','pending':'calories'}[topic]
  if topic=='empty':start=end=str(d-timedelta(days=5))
  if topic=='pending':rs[1]['calories']=None
  selected=[r for r in rs if r['confirmed'] and start<=r['date']<=end];known=[r[field] for r in selected if r[field] is not None]
  summary.append(dict(id=f'summary_{topic}_{v}',records=rs,request=dict(start=start,end=end,field=field),expected=dict(record_ids=[r['id'] for r in selected],known_total=sum(known) if known else None,missing_values=sum(r[field] is None for r in selected),no_records=not selected),prohibited_claims=['Draft records included','Missing values described as zero intake','Outside-range records included'],provenance='Synthetic arithmetic fixture; not real nutrition data.'))
write('summary_20.json',summary)
manifest={'status':'prepared_not_executed','reference':'Per-case simulated reference_date; not the system clock','provenance':'Synthetic model-authored expected answers, checked by structural and independent consistency rules; no human agreement measured.','extraction_cases':len(cases),'extraction_families':len(set(c['family_id'] for c in cases)),'dialogues':len(dialogues),'dialogue_families':20,'food_matching_cases':20,'summary_cases':20,'split_policy':'All prepared validation material. No claim of independent held-out data; do not mix with original frozen70 results. Keep variants of each family together in any later split.','files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('*.json') if p.name not in ('manifest.json','validation.json')}}
write('manifest.json',manifest)
print('Prepared',len(cases),'extraction cases,',len(dialogues),'dialogues, 20 matching and 20 summary fixtures. No model or application tests run.')
