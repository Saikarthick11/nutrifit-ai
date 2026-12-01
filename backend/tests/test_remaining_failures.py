from datetime import date
import pytest
from extraction import baseline, normalize_names
from models import Extraction
TODAY=date(2026,11,28)
@pytest.mark.parametrize('text,quantity', [('I ate four eggs today',4),('I ate seven bananas today',7),('I ate 210 grams of salmon today',210),('I ate 250 of chicken today',250)])
def test_explicit_quantities(text,quantity):
    assert baseline(text,TODAY).foods[0].quantity==quantity

def test_followup_preserves_other_foods_and_date():
    previous=Extraction(intent='meal_log',date=TODAY,foods=[{'name':'bread','quantity':2,'unit':'slices'},{'name':'rice'}])
    result=baseline('175 grams',TODAY,previous)
    assert result.foods[0]==previous.foods[0]
    assert result.foods[1].quantity==175 and result.foods[1].unit=='grams'
    assert result.date==TODAY and previous.foods[1].quantity is None

def test_correction_replaces_same_food_only():
    result=baseline('I ate 2 eggs and 1 banana today, actually make that 4 eggs.',TODAY)
    assert [(x.name,x.quantity) for x in result.foods]==[('eggs',4),('banana',1)]

def test_repeated_food_without_correction_is_preserved():
    assert [x.quantity for x in baseline('I ate 2 eggs and 1 egg today',TODAY).foods]==[2,1]

def test_named_month_date():
    assert baseline('I ate 1 apple on October 8, 2026.',TODAY).date==date(2026,10,8)

def test_advice_is_not_history():
    assert baseline('How much protein should I eat today?',TODAY)==Extraction(intent='unknown')
    assert baseline('Show my protein today',TODAY).intent=='history'

def test_rejected_output_drops_extracted_fields():
    draft=Extraction(intent='unknown',date=TODAY,foods=[{'name':'apple'}],workouts=[{'name':'run'}])
    assert normalize_names(draft)==Extraction(intent='unknown')

def test_unit_alias_does_not_convert_amount():
    draft=Extraction(intent='meal_log',foods=[{'name':'chicken','quantity':125,'unit':'g'}])
    result=normalize_names(draft)
    assert result.foods[0].quantity==125 and result.foods[0].unit=='grams'
    draft.foods[0].unit='small bowl'
    assert normalize_names(draft).foods[0].unit=='small bowl'

@pytest.mark.parametrize('raw,expected',[('kiwis','kiwi'),('pears','pear')])
def test_more_countable_aliases(raw,expected):
    e=normalize_names(Extraction(intent='meal_log',foods=[{'name':raw,'quantity':2,'unit':'count'}]))
    assert e.foods[0].name==expected and e.foods[0].quantity==2

@pytest.mark.parametrize('raw,expected',[('weights','weight training'),('hike','hiking'),('rowed','rowing'),('danced','dancing'),('jogged','jogging')])
def test_more_activity_aliases(raw,expected):
    e=normalize_names(Extraction(intent='workout_log',workouts=[{'name':raw,'duration_minutes':75}]))
    assert e.workouts[0].name==expected and e.workouts[0].duration_minutes==75

def test_unnamed_food_cannot_be_ready():
    from extraction import missing_slots
    e=normalize_names(Extraction(intent='meal_log',date=TODAY,foods=[{'name':'it','quantity':2,'unit':'portions'}]))
    assert missing_slots(e)==['foods']

def test_gemini_timeout_preserves_safe_error(monkeypatch):
    from google import genai
    import httpx
    from extraction import llm
    monkeypatch.setenv('GEMINI_API_KEY','test')
    monkeypatch.setattr(genai,'Client',lambda **kw: (_ for _ in ()).throw(httpx.ReadTimeout('private request')))
    with pytest.raises(RuntimeError,match='draft has not changed') as exc:
        llm([{'role':'user','content':'I ate eggs'}],TODAY)
    assert 'private' not in str(exc.value)


def test_new_sentence_regressions():
    from extraction import baseline
    from datetime import date
    day=date(2026,12,1)
    f=baseline('Today I ate half a cup of oatmeal.',day).foods[0]
    assert (f.quantity,f.unit)==(.5,'cups')
    f=baseline('I ate 2 toast slices and eggs today.',day).foods[0]
    assert (f.quantity,f.unit)==(2,'slices')
    for text,start,end in [('Show my meals from yesterday.','2026-11-30','2026-11-30'),('Show my records for last week.','2026-11-23','2026-11-29')]:
        e=baseline(text,day)
        assert e.intent=='history' and str(e.date)==start and str(e.end_date)==end
