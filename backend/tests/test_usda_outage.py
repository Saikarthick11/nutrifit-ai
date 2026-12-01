from datetime import datetime,timezone,timedelta
import pytest
from fastapi.testclient import TestClient
from storage import Store
from main import create_app
import nutrition
from test_workflow import DATA

def unavailable(): raise RuntimeError('USDA temporarily unavailable')

def test_cache_persistent_fresh_and_stale(tmp_path):
    url='sqlite:///'+str(tmp_path/'cache.db');s=Store(url)
    value,info=nutrition.cached_lookup(s,'detail:123',lambda:DATA)
    assert not info['cached']
    s=Store(url)
    value,info=nutrition.cached_lookup(s,'detail:123',unavailable)
    assert info['cached'] and not info['stale'] and value==DATA
    s.cache_put('detail:123',DATA,(datetime.now(timezone.utc)-timedelta(days=2)).isoformat())
    value,info=nutrition.cached_lookup(s,'detail:123',unavailable)
    assert info['stale'] and value==DATA
    s.cache_put('detail:123',DATA,(datetime.now(timezone.utc)-timedelta(days=31)).isoformat())
    with pytest.raises(RuntimeError): nutrition.cached_lookup(s,'detail:123',unavailable)
    with pytest.raises(RuntimeError): nutrition.cached_lookup(s,'missing',unavailable)

def test_pending_save_edit_resolve_and_no_duplicates(monkeypatch):
    with TestClient(create_app(Store('sqlite:///:memory:'))) as c:
        s=c.post('/conversations',json={}).json();base='/conversations/'+s['id']
        s=c.post(base+'/messages',json={'version':s['version'],'text':'I ate 2 eggs today'}).json()
        assert c.post(base+'/confirm',json={'version':s['version']}).status_code==422
        saved=c.post(base+'/confirm',json={'version':s['version'],'allow_pending':True}).json()
        assert saved['status']=='confirmed' and 'Nutrition is pending' in saved['reply']
        c.post(base+'/confirm',json={'version':s['version'],'allow_pending':True})
        day=saved['extraction']['date'];url=f'/history?start={day}&end={day}'
        h=c.get(url).json();assert len(h['records'])==1
        assert h['foods_missing_nutrients']['kcal']==1 and h['foods_with_nutrients']['kcal']==0
        a=c.post('/answers',json={'scope':'questions','text':'How much protein did I log today'}).json()
        assert 'nutrition unavailable' in a['reply'] and '0 g recorded' not in a['reply']
        assert c.post('/favorites',json={'record_id':saved['id'],'name':'eggs'}).status_code==422
        edit=c.post('/records/'+saved['id']+'/edit',json={}).json();assert edit['status']=='nutrition'
        monkeypatch.setattr(nutrition,'detail',lambda _:DATA)
        path='/conversations/'+edit['id']
        result=c.post(path+'/nutrition',json={'version':edit['version'],'food_index':0,'fdc_id':123,'grams':100});assert result.status_code==200,result.text
        edit=result.json();assert edit['status']=='ready'
        assert c.post(path+'/confirm',json={'version':edit['version']}).status_code==200
        h=c.get(url).json();assert len(h['records'])==1 and h['known_totals']['kcal']==150
        assert h['foods_missing_nutrients']['kcal']==0

def test_pending_cannot_bypass_missing_fields():
    with TestClient(create_app(Store('sqlite:///:memory:'))) as c:
        s=c.post('/conversations',json={}).json();base='/conversations/'+s['id']
        s=c.post(base+'/messages',json={'version':s['version'],'text':'I ate eggs today'}).json()
        assert c.post(base+'/confirm',json={'version':s['version'],'allow_pending':True}).status_code==422

def test_cached_food_can_be_selected_during_outage(monkeypatch):
    store=Store('sqlite:///:memory:')
    store.cache_put('detail:123',DATA,(datetime.now(timezone.utc)-timedelta(days=3)).isoformat())
    monkeypatch.setattr(nutrition,'detail',lambda _: unavailable())
    with TestClient(create_app(store)) as c:
        d=c.get('/foods/123');assert d.status_code==200 and d.json()['cache']['stale']
        s=c.post('/conversations',json={}).json();path='/conversations/'+s['id']
        s=c.post(path+'/messages',json={'version':s['version'],'text':'I ate 2 eggs today'}).json()
        r=c.post(path+'/nutrition',json={'version':s['version'],'food_index':0,'fdc_id':123,'grams':100})
        assert r.status_code==200,r.text
        s=r.json();assert s['nutrition']['0']['cache']['stale']
        assert s['nutrition']['0']['nutrients']['kcal']==150 and s['status']=='ready'

def test_partial_pending_counts_only_missing_food(monkeypatch):
    monkeypatch.setattr(nutrition,'detail',lambda _:DATA)
    with TestClient(create_app(Store('sqlite:///:memory:'))) as c:
        s=c.post('/conversations',json={}).json();path='/conversations/'+s['id']
        s=c.post(path+'/messages',json={'version':s['version'],'text':'I ate 2 eggs and 1 banana and walked for 10 minutes today'}).json()
        s=c.post(path+'/nutrition',json={'version':s['version'],'food_index':0,'fdc_id':123,'grams':100}).json()
        s=c.post(path+'/confirm',json={'version':s['version'],'allow_pending':True}).json()
        day=s['extraction']['date'];h=c.get('/history',params={'start':day,'end':day}).json()
        assert h['known_totals']['kcal']==150 and h['foods_missing_nutrients']['kcal']==1
        assert h['foods_with_nutrients']['kcal']==1
        assert h['records'][0]['extraction']['workouts'][0]['duration_minutes']==10


def test_wider_search_refreshes_legacy_cache_and_keeps_outage_fallback(monkeypatch):
    import hashlib
    key='search:'+hashlib.sha256(b'orange juice').hexdigest()
    store=Store('sqlite:///:memory:')
    old=[{'fdc_id':1,'description':'old fixture','data_type':'Foundation'}]
    store.cache_put(key,old,datetime.now(timezone.utc).isoformat())
    monkeypatch.setattr(nutrition,'search',lambda q:unavailable())
    assert nutrition.cached_search(store,'orange juice')[0]['fdc_id']==1
    monkeypatch.setattr(nutrition,'search',lambda q:[{'fdc_id':2,'description':'new fixture','data_type':'Foundation'}])
    assert nutrition.cached_search(store,'orange juice')[0]['fdc_id']==2
    monkeypatch.setattr(nutrition,'search',lambda q:unavailable())
    assert nutrition.cached_search(store,'orange juice')[0]['fdc_id']==2
