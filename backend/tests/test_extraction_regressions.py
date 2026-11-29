from datetime import date
import pytest
from extraction import baseline, missing_slots
TODAY=date(2026,3,1)
@pytest.mark.parametrize('text,name,quantity,unit',[
 ('I ate 75 grams of roasted tofu today','roasted tofu',75,'grams'),
 ('I had 1/2 cups of oatmeal today','oatmeal',.5,'cups'),
 ('I consumed an apple today','apple',1,'count'),
 ('I ate 140 grams of chicken fried rice today','chicken fried rice',140,'grams'),
 ('I drank 220 ml of milk today','milk',220,'milliliters'),
])
def test_food_identity(text,name,quantity,unit):
 e=baseline(text,TODAY)
 assert [(f.name,f.quantity,f.unit) for f in e.foods]==[(name,quantity,unit)]
 assert missing_slots(e)==[]
@pytest.mark.parametrize('text,expected',[
 ('I swam for 1.5 hours today',[('swimming',90)]),
 ('Today I rowed for 90 seconds and walked for 12 minutes',[('rowing',1.5),('walking',12)]),
 ('Today I finished 35 minutes of weight training',[('weight training',35)]),
 ('My hiking session today lasted 47 minutes',[('hiking',47)]),
 ('I ran 8 kilometers today',[('running',None)]),
])
def test_durations(text,expected):
 assert [(w.name,w.duration_minutes) for w in baseline(text,TODAY).workouts]==expected
@pytest.mark.parametrize('text,start,end',[
 ('Retrieve nutrition for last 3 days including today',date(2026,2,27),TODAY),
 ('Show this month nutrition',TODAY,TODAY),
 ('Show last week nutrition',date(2026,2,16),date(2026,2,22)),
])
def test_calendar_boundaries(text,start,end):
 e=baseline(text,TODAY);assert (e.date,e.end_date)==(start,end)
def test_edits_preserve_slots():
 original=baseline('I ate 3 eggs today',TODAY)
 added=baseline('Add 4 slices of toast to that meal',TODAY,original)
 assert baseline('Remove the toast; I only ate the eggs',TODAY,added)==original
 assert len(added.foods)==2

def test_replacement_and_fraction():
 original=baseline('I ate 4 apples yesterday',TODAY)
 replaced=baseline('It was 4 bananas instead of apples',TODAY,original)
 half=baseline('Actually I ate half that amount',TODAY,replaced)
 assert [(f.name,f.quantity) for f in half.foods]==[('banana',2)]
 assert half.date==date(2026,2,28)
 assert replaced.foods[0].quantity==4

def test_history_end_edit():
 original=baseline('Show nutrition from 2026-02-01 to 2026-02-14',TODAY)
 e=baseline('Change the end date to 2026-02-21',TODAY,original)
 assert (e.date,e.end_date)==(date(2026,2,1),date(2026,2,21))
@pytest.mark.parametrize('text',['I will swim for 20 minutes tomorrow','I did not walk for 10 minutes today','Should I eat tofu?'])
def test_non_events(text):
 assert baseline(text,TODAY).intent=='unknown'
def test_invalid_date():
 with pytest.raises(ValueError):
  baseline('I ate 2 eggs on 2026-02-30',TODAY)
def test_followup():
 e=baseline('80 grams',TODAY,baseline('I ate grilled tofu yesterday',TODAY))
 assert e.foods[0].name=='grilled tofu'
 assert e.foods[0].quantity==80
 assert e.date==date(2026,2,28)
 assert missing_slots(e)==[]
