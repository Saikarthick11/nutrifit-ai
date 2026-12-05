from datetime import date
import answers
from test_workflow import client
from test_personal import c, meal, confirm

def ask(c,monkeypatch,topic='protein',**kw):
    plan=answers.Plan(start=date(2026,11,18),end=date(2026,11,18),topic=topic,**kw)
    monkeypatch.setattr(answers,'plan_question',lambda *_:plan)
    return c.post('/answers',json={'scope':'questions','text':'my question'})

def test_answers_use_confirmed_data_without_writing(c,monkeypatch):
    pending=meal(c)
    assert 'no meals logged' in ask(c,monkeypatch).json()['reply']
    confirm(c,pending)
    result=ask(c,monkeypatch).json()
    assert '24 g recorded' in result['reply']
    assert result['source']=='Dashboard / Journal'
    assert len(c.get('/history?start=2026-11-18&end=2026-11-18').json()['records'])==1

def test_unknown_nutrients_not_presented_as_zero(c,monkeypatch):
    confirm(c,meal(c))
    reply=ask(c,monkeypatch,'carbs').json()['reply']
    assert 'nutrition unavailable' in reply and '0 g recorded' not in reply

def test_comparison_and_empty_previous(c,monkeypatch):
    confirm(c,meal(c))
    reply=ask(c,monkeypatch,'calories',compare=True).json()['reply']
    assert '300 kcal' in reply and '2026-11-17' in reply and 'no meals logged' in reply

def test_unsupported_no_record_access(c,monkeypatch):
    assert ask(c,monkeypatch,'unsupported').json()['source'] is None

def test_invalid_date_and_request(c,monkeypatch):
    monkeypatch.setattr(answers,'plan_question',lambda *_:answers.Plan(start=date(2026,11,19),end=date(2026,11,19),topic='summary'))
    assert c.post('/answers',json={'scope':'weekly','text':'tomorrow'}).status_code==422
    assert c.post('/answers',json={'scope':'other','text':'hi'}).status_code==422

def test_followup_context_passed(c,monkeypatch):
    def plan(body,today):
        assert body.context.topic=='calories'
        return body.context.model_copy(update={'topic':'protein'})
    monkeypatch.setattr(answers,'plan_question',plan)
    r=c.post('/answers',json={'scope':'weekly','text':'and protein?','context':{'start':'2026-11-12','end':'2026-11-18','topic':'calories','compare':False}})
    assert r.status_code==200 and r.json()['context']['topic']=='protein'
    assert r.json()['source']=='Insights'


def test_weekly_starter_uses_exact_seven_days_without_provider(monkeypatch):
    from google import genai
    monkeypatch.setattr(genai,'Client',lambda **kw:(_ for _ in ()).throw(AssertionError('Network must not be needed')))
    p=answers.plan_question(answers.Ask(scope='weekly',text='Compare my protein with the previous week'),date(2026,11,25))
    assert p.start==date(2026,11,19) and p.end==date(2026,11,25) and p.compare


def test_starter_does_not_override_followup_context():
    previous=answers.Plan(start=date(2026,11,1),end=date(2026,11,7),topic='protein')
    assert answers.quick_plan(answers.Ask(scope='weekly',text='Which day had the most logged calories?',context=previous),date(2026,11,25)) is None


def test_question_timeout_has_safe_actionable_message(monkeypatch):
    import httpx,pytest
    from google import genai
    monkeypatch.setenv('GEMINI_API_KEY','test-key')
    monkeypatch.setattr(genai,'Client',lambda **kw:(_ for _ in ()).throw(httpx.ReadTimeout('sensitive upstream details')))
    with pytest.raises(RuntimeError,match='took too long') as exc:
        answers.plan_question(answers.Ask(scope='weekly',text='Show my calories'),date(2026,11,25))
    assert 'sensitive' not in str(exc.value)


def test_compound_plan_and_totals(c,monkeypatch):
    body=answers.Ask(scope='questions',text='What did i eat for lunch today and how much protein was there')
    plan=answers.quick_plan(body,date(2026,11,18))
    assert plan.topic=='meals' and plan.meal_type=='lunch' and plan.include_nutrients==['protein']
    confirm(c,meal(c))
    reply=ask(c,monkeypatch,'meals',include_nutrients=['protein','carbs']).json()['reply']
    assert 'rice' in reply and 'Protein: 24 g recorded' in reply
    assert 'Carbs: nutrition unavailable' in reply


def test_protein_ranking_uses_protein_handles_ties_and_unknown():
    body=answers.Ask(scope='weekly',text='In my last 2 days which day did i eat most protein')
    plan=answers.quick_plan(body,date(2026,11,18))
    assert plan.start==date(2026,11,17) and plan.end==date(2026,11,18)
    assert plan.metric=='protein' and not plan.compare
    class Store:
        values=[30,10]
        def history(self,a,b,meal_type=None):
            assert (a,b)==(plan.start,plan.end)
            return {'records':[{'date':day,'extraction':{'intent':'meal_log'},'nutrition':{'0':{'nutrients':{'protein_g':v,'kcal':k}}}} for day,v,k in zip(['2026-11-17','2026-11-18'],self.values,[100,500])],'foods_missing_nutrients':{'protein_g':1}}
    store=Store()
    reply=answers.answer(store,body,date(2026,11,18))['reply']
    assert '30 g on 2026-11-17' in reply and 'ranking is incomplete' in reply
    store.values=[30,30]
    assert '2026-11-17, 2026-11-18' in answers.answer(store,body,date(2026,11,18))['reply']
    store.values=[None,None]
    reply=answers.answer(store,body,date(2026,11,18))['reply']
    assert 'No recorded protein values' in reply and 'Highest recorded' not in reply
