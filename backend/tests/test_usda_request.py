import httpx
import pytest
import nutrition

def test_transient_failure_retries(monkeypatch):
    calls=[]
    class Client:
        def __init__(self,**kwargs): pass
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def get(self,*args,**kwargs):
            calls.append(1)
            if len(calls)==1: raise httpx.ConnectError('secret url')
            return httpx.Response(200,json={'foods':[]},request=httpx.Request('GET','https://example.com'))
    monkeypatch.setenv('USDA_API_KEY','test')
    monkeypatch.setattr(nutrition.httpx,'Client',Client)
    assert nutrition.search('dal')==[] and len(calls)==2

def test_rate_limit_is_safe_and_not_retried(monkeypatch):
    calls=[]
    class Client:
        def __init__(self,**kwargs): pass
        def __enter__(self): return self
        def __exit__(self,*args): pass
        def get(self,*args,**kwargs):
            calls.append(1)
            return httpx.Response(429,request=httpx.Request('GET','https://example.com?api_key=secret'))
    monkeypatch.setenv('USDA_API_KEY','test')
    monkeypatch.setattr(nutrition.httpx,'Client',Client)
    with pytest.raises(RuntimeError,match='request limit') as exc: nutrition.search('dal')
    assert 'secret' not in str(exc.value) and len(calls)==1


def test_search_uses_bounded_wider_candidates(monkeypatch):
    captured={}
    def request(path,params):
        captured.update(params)
        return {'foods':[]}
    monkeypatch.setattr(nutrition,'request',request)
    assert nutrition.search('orange juice')==[]
    assert captured['pageSize']==25 and captured['dataType']==nutrition.SUPPORTED
