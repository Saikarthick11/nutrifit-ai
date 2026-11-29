from test_workflow import client
from models import Extraction,Food
from conversation_help import conversational_reply
import main

def test_greeting_is_not_an_entry(client,monkeypatch):
    monkeypatch.setattr(main,'llm',lambda *args:(_ for _ in ()).throw(AssertionError('Greeting should not extract')))
    s=client.post('/conversations',json={'mode':'llm'}).json()
    for text in ['Hellp','Hello','how are you','thanks','help me']:
        r=client.post(f'/conversations/{s["id"]}/messages',json={'version':s['version'],'text':text})
        assert r.status_code==200
        s=r.json();assert s['extraction'] is None
        assert 'Tell me about one meal' not in s['reply']

def test_smalltalk_preserves_pending_food(client,monkeypatch):
    monkeypatch.setattr(main,'llm',lambda *args:Extraction(intent='meal_log',foods=[Food(name='eggs',unit='count')]))
    s=client.post('/conversations',json={'mode':'llm'}).json()
    s=client.post(f'/conversations/{s["id"]}/messages',json={'version':s['version'],'text':'I ate eggs'}).json()
    r=client.post(f'/conversations/{s["id"]}/messages',json={'version':s['version'],'text':'thank you'}).json()
    assert r['extraction']==s['extraction']
    assert 'How many eggs' in r['reply']

def test_greeting_with_meal_is_not_swallowed():
    assert conversational_reply('Hi, I ate two eggs today') is None

def test_questions_greeting_preserves_context(client):
    context={'start':'2026-11-19','end':'2026-11-25','topic':'protein','compare':True}
    r=client.post('/answers',json={'scope':'weekly','text':'Hello','context':context})
    assert r.status_code==200 and r.json()['context']==context
    assert r.json()['source'] is None
