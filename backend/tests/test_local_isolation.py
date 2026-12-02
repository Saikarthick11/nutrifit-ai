from fastapi.testclient import TestClient
from main import create_app
from storage import Store


def test_separate_local_databases_do_not_share_chats_or_journal(tmp_path):
    first=Store('sqlite:///'+str(tmp_path/'first.db'))
    second=Store('sqlite:///'+str(tmp_path/'second.db'))
    with TestClient(create_app(first)) as a, TestClient(create_app(second)) as b:
        state=a.post('/conversations',json={}).json()
        path='/conversations/'+state['id']
        state=a.post(path+'/messages',json={'version':state['version'],'text':'I walked for 20 minutes today'}).json()
        saved=a.post(path+'/confirm',json={'version':state['version']})
        assert saved.status_code==200
        day=state['extraction']['date']
        assert len(a.get('/history',params={'start':day,'end':day}).json()['records'])==1
        assert b.get(path).status_code==404
        assert b.get('/history',params={'start':day,'end':day}).json()['records']==[]
    first.engine.dispose()
    second.engine.dispose()
