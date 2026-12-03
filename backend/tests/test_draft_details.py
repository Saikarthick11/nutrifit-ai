from test_workflow import client


def test_details_complete_without_provider_and_reject_stale(client):
    c=client.post('/conversations',json={'mode':'baseline'}).json()
    c=client.post(f"/conversations/{c['id']}/messages",json={'version':c['version'],'text':'I ate bread and 2 eggs'}).json()
    e=c['extraction']
    for f in e['foods']:
        if f['quantity'] is None: f['quantity']=2
        if not f['unit']: f['unit']='slices' if f['name']=='bread' else 'count'
    body={'version':c['version'],'date':'2026-01-01','foods':e['foods'],'workouts':e['workouts']}
    r=client.post(f"/conversations/{c['id']}/details",json=body)
    assert r.status_code==200
    assert r.json()['status']=='nutrition'
    assert r.json()['extraction']['date']=='2026-01-01'
    assert client.post(f"/conversations/{c['id']}/details",json=body).status_code==409
    assert client.get('/history?start=2026-01-01&end=2026-01-01').json()['records']==[]


def test_details_reject_future_and_changed_food(client):
    c=client.post('/conversations',json={'mode':'baseline'}).json()
    c=client.post(f"/conversations/{c['id']}/messages",json={'version':c['version'],'text':'I ate 2 eggs today'}).json()
    body={'version':c['version'],'date':'2999-01-01','foods':c['extraction']['foods'],'workouts':[]}
    assert client.post(f"/conversations/{c['id']}/details",json=body).status_code==422
    body['date']='2026-01-01';body['foods'][0]['name']='rice'
    assert client.post(f"/conversations/{c['id']}/details",json=body).status_code==422
