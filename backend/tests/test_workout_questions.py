from datetime import date
import pytest
from test_workflow import client
from workouts import activity_name,quick_workout_query,workout_reply
from answers import Ask,Plan,plan_question

TODAY=date(2026,12,5)

@pytest.fixture
def seeded(client,monkeypatch):
    import main
    monkeypatch.setattr(main,'today',lambda:TODAY)
    store=client.app.state.store
    fixtures=[('mon','2026-11-30','weight training',20,True,False),('wed','2026-12-02','strength training',30,True,False),('thu','2026-12-03','resistance training',12,True,True),('tue','2026-12-01','ran',15,True,False),('fri','2026-12-04','running',10,True,False),('fri2','2026-12-04','running',5,True,False),('sat','2026-12-05','walking',8,True,False),('old','2026-11-29','weight lifting',40,True,False),('draft','2026-12-05','weight training',100,False,False)]
    for id,day,name,minutes,confirmed,mixed in fixtures:
        e={'intent':'mixed_log' if mixed else 'workout_log','date':day,'end_date':None,'foods':[{'name':'rice','quantity':100,'unit':'grams'}] if mixed else [],'workouts':[{'name':name,'duration_minutes':minutes}]}
        s=store.create({'id':id,'version':0,'mode':'baseline','status':'draft','extraction':e,'nutrition':{},'messages':[]})
        if confirmed:s['status']='confirmed';store.save(s,0,{'extraction':e,'nutrition':{}})
    return client


def ask(c,text,context=None,scope='weekly'):
    r=c.post('/answers',json={'text':text,'scope':scope,'context':context})
    assert r.status_code==200,r.text
    return r.json()


def test_activity_days_week_boundaries_aliases_mixed_and_draft_exclusion(seeded):
    result=ask(seeded,'Which days did I do weight training this week?')
    text=result['reply']
    assert result['context']['workout_types']==['weight training']
    assert result['context']['start']=='2026-11-30'
    for day in ['Monday, 2026-11-30','Wednesday, 2026-12-02','Thursday, 2026-12-03']:assert day in text
    assert '62 minutes total' in text and 'Logged on 3 day(s)' in text
    assert 'running' not in text and '40 minutes' not in text and '100 minutes' not in text


def test_followup_replaces_activity_keeps_dates_and_all_workouts_clears_filter(seeded):
    first=ask(seeded,'Which days did I do weight training this week?')
    followup=ask(seeded,'And running?',first['context'])
    assert followup['context']['workout_types']==['running']
    assert followup['context']['start']==first['context']['start']
    assert '30 minutes total' in followup['reply']
    assert 'Tuesday, 2026-12-01: running, 15 minutes.' in followup['reply']
    assert 'Friday, 2026-12-04: running, 15 minutes.' in followup['reply']
    assert 'weight training' not in followup['reply']
    all_workouts=ask(seeded,'Show all workouts',followup['context'])
    assert all_workouts['context']['workout_types']==[]
    assert '100 minutes total' in all_workouts['reply'] and '7 recorded workout(s)' in all_workouts['reply']


def test_multiple_activities_are_or_filter_and_empty_is_explicit(seeded):
    text=ask(seeded,'Which days did I do weight training or running this week?')['reply']
    assert '92 minutes total' in text and 'walking' not in text
    empty=ask(seeded,'Which days did I swim this week?')['reply']
    assert 'No matching workouts logged' in empty and '0 minutes' not in empty


def test_date_only_followup_preserves_activity_and_uses_previous_calendar_week(seeded):
    first=ask(seeded,'Which days did I do weight training this week?')
    result=ask(seeded,'Last week?',first['context'])
    assert result['context']['start']=='2026-11-23' and result['context']['end']=='2026-11-29'
    assert result['context']['workout_types']==['weight training']
    assert 'Sunday, 2026-11-29' in result['reply'] and '40 minutes total' in result['reply']


def test_starters_work_without_gemini(monkeypatch):
    from google import genai
    monkeypatch.setattr(genai,'Client',lambda **kw:(_ for _ in ()).throw(AssertionError('No provider call expected')))
    for text in ['Which days did I run this week?','Show my workouts this week','How many minutes did I do weight training this week?']:
        assert plan_question(Ask(text=text,scope='weekly'),TODAY).topic=='workouts'


def test_explicit_dates_and_unknown_constraints_are_not_dropped():
    p=quick_workout_query('Which days did I run from 2026-11-01 to 2026-11-07?',TODAY,'questions')
    assert p['start']==date(2026,11,1) and p['end']==date(2026,11,7)
    assert quick_workout_query('Which days did I run over 30 minutes this week?',TODAY,'weekly') is None
    assert activity_name('weightlifting')=='weight training'
    assert activity_name('trail running')!='running'


def test_future_and_reversed_dates_are_rejected(seeded):
    for text in ['Which days did I run from 2026-12-05 to 2026-12-20?','Which days did I run from 2026-12-05 to 2026-12-01?']:
        assert seeded.post('/answers',json={'scope':'weekly','text':text}).status_code==422


def test_unknown_duration_is_not_zero_and_totals_are_partial():
    records=[{'date':'2026-12-01','extraction':{'intent':'workout_log','workouts':[{'name':'running','duration_minutes':None},{'name':'run','duration_minutes':20}]}}]
    reply=workout_reply(records,date(2026,12,1),TODAY,['running'])
    assert '20 known minutes total' in reply and 'Duration missing for 1' in reply
    assert '(partial)' in reply
    records[0]['extraction']['workouts'][1]['duration_minutes']=None
    reply=workout_reply(records,date(2026,12,1),TODAY,['running'])
    assert 'duration unavailable' in reply and '0 minutes' not in reply


def test_gemini_planner_schema_and_followup_context_keep_activity_filters(monkeypatch):
    import json
    from types import SimpleNamespace
    from google import genai
    from google.genai import types
    monkeypatch.setenv('GEMINI_API_KEY','test')
    previous=Plan(start=date(2026,11,30),end=TODAY,topic='workouts',workout_types=['running'])
    class Client:
        def __init__(self,**kwargs):self.models=self
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def generate_content(self,**kwargs):
            context=json.loads(kwargs['contents'])
            assert context['previous_context']['workout_types']==['running']
            assert 'workout_types' in kwargs['config'].response_json_schema['properties']
            plan={'start':'2026-11-30','end':'2026-12-05','topic':'workouts','workout_types':['weight lifting']}
            return SimpleNamespace(text=json.dumps(plan),candidates=[SimpleNamespace(finish_reason=types.FinishReason.STOP)])
    monkeypatch.setattr(genai,'Client',Client)
    p=plan_question(Ask(text='Can you list the dates I lifted weights in that period?',scope='weekly',context=previous),TODAY)
    assert p.workout_types==['weight lifting'] and p.start==previous.start


def test_workout_filter_ignores_inherited_meal_label_for_record_lookup(seeded,monkeypatch):
    import answers
    monkeypatch.setattr(answers,'plan_question',lambda *_:Plan(start=date(2026,11,30),end=TODAY,topic='workouts',workout_types=['running'],meal_type='lunch'))
    reply=ask(seeded,'my workout question')['reply']
    assert '30 minutes total' in reply
