from datetime import date
from fastapi.testclient import TestClient
from main import create_app
from storage import Store
from extraction import baseline, missing_slots
import nutrition


def test_mixed_followups_preserve_both_parts():
    today=date(2026,11,28)
    e=baseline('I ate eggs and walked today',today)
    assert e.intent=='mixed_log'
    e=baseline('2',today,e)
    assert e.foods[0].quantity==2
    assert missing_slots(e)==['workouts.0.duration_minutes']
    e=baseline('30 minutes',today,e)
    assert not missing_slots(e)
    e=baseline('Actually walked for 20 minutes',today,e)
    assert e.intent=='mixed_log' and e.foods[0].quantity==2
    assert e.workouts[0].duration_minutes==20 and e.date==today


def test_mixed_requires_nutrition_and_saves_both_once(monkeypatch):
    monkeypatch.setattr(nutrition,'detail',lambda _: {'fdcId':123,'description':'Eggs fixture','dataType':'SR Legacy','foodNutrients':[{'nutrient':{'id':1008,'unitName':'kcal'},'amount':150}]})
    with TestClient(create_app(Store('sqlite:///:memory:'))) as c:
        s=c.post('/conversations',json={}).json();base='/conversations/'+s['id']
        r=c.post(base+'/messages',json={'version':s['version'],'text':'I ate 2 eggs and walked for 30 minutes today'})
        assert r.status_code==200,r.text
        s=r.json();assert s['status']=='nutrition'
        assert c.post(base+'/confirm',json={'version':s['version']}).status_code==422
        s=c.post(base+'/nutrition',json={'version':s['version'],'food_index':0,'fdc_id':123,'grams':100}).json()
        assert s['status']=='ready'
        r=c.post(base+'/confirm',json={'version':s['version']});assert r.status_code==200,r.text
        assert 'meal and workout have been recorded' in r.json()['reply']
        c.post(base+'/confirm',json={'version':s['version']})
        h=c.get('/history?start=2000-01-01&end=2099-01-01').json()
        assert len(h['records'])==1
        assert h['known_totals']['kcal']==150
        assert h['records'][0]['extraction']['workouts'][0]['duration_minutes']==30


def test_different_days_not_silently_combined():
    assert baseline('I ate 2 eggs yesterday and walked for 30 minutes today',date(2026,11,28)).intent=='unknown'
