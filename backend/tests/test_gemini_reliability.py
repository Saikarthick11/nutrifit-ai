from datetime import date
from types import SimpleNamespace
import pytest
import extraction
from models import Extraction

@pytest.mark.parametrize('status,retryable',[(503,True),(500,True),(429,False),(401,False),(400,False)])
def test_transient_retry_is_bounded_and_preserves_request(monkeypatch,status,retryable):
    from google import genai
    from google.genai import errors
    monkeypatch.setenv('GEMINI_API_KEY','test')
    monkeypatch.delenv('GEMINI_MODEL',raising=False)
    monkeypatch.setattr(extraction.time,'sleep',lambda _:None)
    requests=[]
    expected=Extraction(intent='workout_log',date=date(2026,12,4),workouts=[{'name':'running','duration_minutes':20}])
    class Client:
        def __init__(self,**kw):self.models=self
        def __enter__(self):return self
        def __exit__(self,*a):pass
        def generate_content(self,**kw):
            requests.append(kw['contents'])
            if len(requests)==1:raise errors.APIError(status,{'message':'secret-request-data'})
            return SimpleNamespace(text=expected.model_dump_json(),model_version='gemini-3.5-flash-lite',candidates=[SimpleNamespace(finish_reason='STOP')])
    monkeypatch.setattr(genai,'Client',Client)
    if retryable:
        assert extraction.llm([{'role':'user','content':'I ran for 20 minutes today'}],date(2026,12,4))==expected
        assert len(requests)==2 and requests[0]==requests[1]
    else:
        with pytest.raises(extraction.GeminiError) as err:extraction.llm([],date(2026,12,4))
        assert len(requests)==1
        assert 'secret' not in str(err.value)
        assert err.value.code=={429:'rate_limit',401:'access_denied',400:'upstream_400'}[status]

def test_persistent_failure_stops_after_one_retry_without_mutating_draft(monkeypatch):
    draft=Extraction(intent='meal_log',foods=[{'name':'eggs','quantity':None,'unit':'count'}])
    before=draft.model_dump();calls=[]
    def fail(*args):
        calls.append(args)
        raise extraction.GeminiError('timeout','Safe timeout',retryable=True)
    monkeypatch.setattr(extraction,'_llm_once',fail)
    monkeypatch.setattr(extraction.time,'sleep',lambda _:None)
    with pytest.raises(extraction.GeminiError,match='Safe timeout'):extraction.llm([],date(2026,12,4),draft)
    assert len(calls)==2 and draft.model_dump()==before
