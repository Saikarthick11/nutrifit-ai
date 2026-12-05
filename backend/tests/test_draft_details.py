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


def test_meal_context_persists_and_filters_questions(client,monkeypatch):
    import main,answers
    from datetime import date
    monkeypatch.setattr(main,'today',lambda:date(2026,12,2))
    for meal_type,quantity,note in [('lunch',1,'Panda Express lunch'),('dinner',2,'Dinner at home')]:
        c=client.post('/conversations',json={'mode':'baseline'}).json()
        c=client.post(f"/conversations/{c['id']}/messages",json={'version':c['version'],'text':'I ate chicken today'}).json()
        foods=[{**f,'quantity':quantity,'unit':'serving'} for f in c['extraction']['foods']]
        c=client.post(f"/conversations/{c['id']}/details",json={'version':c['version'],'date':'2026-12-02','foods':foods,'workouts':[],'meal_type':meal_type,'notes':note}).json()
        r=client.post(f"/conversations/{c['id']}/confirm",json={'version':c['version'],'allow_pending':True})
        assert r.status_code==200
        edit=client.post(f"/records/{c['id']}/edit",json={'mode':'baseline'}).json()
        assert edit['extraction']['meal_type']==meal_type and edit['extraction']['notes']==note
    r=client.post('/answers',json={'scope':'questions','text':'What did I eat for lunch today?'}).json()
    assert 'Panda Express lunch' in r['reply'] and 'Dinner at home' not in r['reply']
    assert r['context']['meal_type']=='lunch'
    monkeypatch.setattr(answers,'plan_question',lambda *_:answers.Plan(start=date(2026,12,2),end=date(2026,12,2),topic='protein',meal_type='lunch'))
    r=client.post('/answers',json={'scope':'questions','text':'How much protein for lunch?'}).json()
    assert 'nutrition unavailable' in r['reply']


def test_complete_walking_goes_directly_to_review_and_confirmation(client,monkeypatch):
    import main
    from datetime import date
    monkeypatch.setattr(main,'today',lambda:date(2026,12,3))
    c=client.post('/conversations',json={'mode':'baseline'}).json()
    c=client.post(f"/conversations/{c['id']}/messages",json={'version':c['version'],'text':'I walked for 30 minutes today'}).json()
    assert c['status']=='ready' and c['missing_fields']==[]
    assert c['extraction']['workouts']==[{'name':'walking','duration_minutes':30}]
    assert c['extraction']['foods']==[] and c['extraction']['date']=='2026-12-03'
    body={'version':c['version']}
    for _ in range(2):
        assert client.post(f"/conversations/{c['id']}/confirm",json=body).status_code==200
    records=client.get('/history?start=2026-12-03&end=2026-12-03').json()['records']
    assert len(records)==1 and records[0]['extraction']['workouts'][0]['duration_minutes']==30


def test_mixed_details_and_confirmation_preserve_reviewed_values(client):
    c=client.post('/conversations',json={'mode':'baseline'}).json()
    c=client.post(f"/conversations/{c['id']}/messages",json={'version':c['version'],'text':'I ate 2 eggs and walked for 30 minutes today'}).json()
    assert c['extraction']['intent']=='mixed_log'
    e=c['extraction']
    e['foods'][0]['quantity']=3
    e['workouts'][0]['duration_minutes']=45
    body={'version':c['version'],'date':'2026-01-01','foods':e['foods'],'workouts':e['workouts'],'meal_type':'breakfast','notes':'Morning walk'}
    response=client.post(f"/conversations/{c['id']}/details",json=body)
    assert response.status_code==200
    c=response.json()
    response=client.post(f"/conversations/{c['id']}/confirm",json={'version':c['version'],'allow_pending':True})
    assert response.status_code==200
    record=client.get('/history?start=2026-01-01&end=2026-01-01').json()['records'][0]['extraction']
    assert record['foods'][0]['quantity']==3
    assert record['workouts'][0]['duration_minutes']==45
    assert record['date']=='2026-01-01'
    assert record['meal_type']=='breakfast' and record['notes']=='Morning walk'


def test_multiple_meal_occasions_do_not_label_every_food_as_breakfast(client):
    c=client.post('/conversations',json={'mode':'baseline'}).json()
    response=client.post(f"/conversations/{c['id']}/messages",json={'version':c['version'],'text':'Today I ate 2 eggs at breakfast and 3 eggs at lunch.'})
    assert response.status_code==200
    e=response.json()['extraction']
    assert e['intent']=='meal_log' and e['meal_type'] is None
    assert [f['quantity'] for f in e['foods']]==[2,3]
