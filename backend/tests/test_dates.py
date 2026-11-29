from datetime import date
from extraction import baseline, enforce_date_context, missing_slots
from models import Extraction

TODAY = date(2026, 11, 25)

def test_history_asks_both_endpoints():
    draft = baseline('Show my nutrition history.', TODAY)
    assert missing_slots(draft) == ['date', 'end_date']
    draft = baseline('2026-11-20', TODAY, draft)
    assert draft.date == date(2026,11,20) and draft.end_date is None
    draft = baseline('2026-11-25', TODAY, draft)
    assert draft.date == date(2026,11,20) and draft.end_date == TODAY

def test_explicit_single_day_stays_single_day():
    draft = baseline('Show my nutrition yesterday', TODAY)
    assert draft.date == draft.end_date == date(2026,11,24)

def test_missing_date_is_not_invented():
    draft = Extraction(intent='meal_log', foods=[{'name':'salmon','quantity':150,'unit':'grams'}], date=TODAY)
    draft = enforce_date_context(draft, [{'role':'user','content':'I ate 150 grams of salmon.'}])
    assert draft.date is None and missing_slots(draft) == ['date']

def test_explicit_date_and_quantity_followup_preserved():
    draft = baseline('I ate apples yesterday', TODAY)
    draft = baseline('2 apples', TODAY, draft)
    assert draft.date == date(2026,11,24)
    result = enforce_date_context(draft, [{'role':'user','content':'I ate apples yesterday'}, {'role':'user','content':'2 apples'}])
    assert result.date == date(2026,11,24)

def test_gemini_start_answer_does_not_complete_range():
    previous = Extraction(intent='history')
    result = Extraction(intent='history',date=TODAY,end_date=TODAY)
    result = enforce_date_context(result,[{'role':'user','content':'2026-11-25'}],previous)
    assert result.date == TODAY and result.end_date is None

def test_gemini_end_answer_preserves_start():
    previous = Extraction(intent='history',date=date(2026,11,20))
    result = Extraction(intent='history',date=TODAY,end_date=TODAY)
    result = enforce_date_context(result,[{'role':'user','content':'today'}],previous)
    assert result.date == previous.date and result.end_date == TODAY

def test_calendar_week_matches_monday_convention():
    for text,start,end in [('Show nutrition this week','2026-11-23','2026-11-25'),('Show nutrition last week','2026-11-16','2026-11-22')]:
        e=baseline(text,TODAY)
        assert str(e.date)==start and str(e.end_date)==end
        e=enforce_date_context(Extraction(intent='history',date=date(2026,11,22),end_date=TODAY),[{'role':'user','content':text}],reference_date=TODAY)
        assert str(e.date)==start and str(e.end_date)==end
