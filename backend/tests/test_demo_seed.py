from datetime import date,timedelta
import json
from pathlib import Path
import pytest
from sqlalchemy import select
from storage import records,conversations
from seed_demo import DATASET,prepare_entries,seed_demo
from test_workflow import client

@pytest.fixture
def dataset():return json.loads(DATASET.read_text())

def test_fixture_contains_only_complete_labelled_synthetic_records(dataset):
    rows=prepare_entries(dataset,date(2026,12,6))
    assert len(rows)==66
    assert sum(e['intent']=='meal_log' for _,_,e,_ in rows)==56
    assert sum(e['intent']=='workout_log' for _,_,e,_ in rows)==10
    assert {e['meal_type'] for _,_,e,_ in rows if e['intent']=='meal_log'}=={'breakfast','lunch','dinner','snack'}
    assert len({when for _,when,_,_ in rows})==14
    assert all(e['notes'].startswith('DEMO DATA') for _,_,e,_ in rows)

def test_seed_preserves_existing_records_and_does_not_duplicate(client,dataset,tmp_path):
    store=client.app.state.store
    e={'intent':'workout_log','date':'2026-12-01','workouts':[{'name':'walking','duration_minutes':11}],'foods':[]}
    state=store.create({'id':'existing','version':0,'status':'draft','extraction':e,'nutrition':{}})
    state['status']='confirmed';store.save(state,0,{'extraction':e,'nutrition':{}})
    original=store.get('existing');history=store.history(date(2026,12,1),date(2026,12,1))
    goals=store.goals()
    assert seed_demo(store,dataset,date(2026,12,6))['add']==66
    assert len(store.history(date(2026,11,23),date(2026,12,6))['records'])==1
    result=seed_demo(store,dataset,date(2026,12,6),apply=True,backup_dir=tmp_path)
    assert result['add']==66 and Path(result['backup']).exists()
    saved=json.loads(Path(result['backup']).read_text())
    assert len(saved['records'])==1 and saved['records'][0]['id']=='existing'
    assert store.get('existing')==original and store.goals()==goals
    again=seed_demo(store,dataset,date(2026,12,6),apply=True,backup_dir=tmp_path)
    assert again['add']==0 and again['skip']==66
    assert len(store.history(date(2026,11,23),date(2026,12,6))['records'])==67
    assert any(r==history['records'][0] for r in store.history(date(2026,12,1),date(2026,12,1))['records'])

def test_date_shift_and_incomplete_payload_rejection(dataset):
    original=prepare_entries(dataset,date(2026,12,6));shifted=prepare_entries(dataset,date(2026,12,13))
    assert all(b[1]-a[1]==timedelta(days=7) for a,b in zip(original,shifted))
    dataset['records'][0]['nutrition']['0']['nutrients']['protein_g']=None
    with pytest.raises(ValueError):prepare_entries(dataset,date(2026,12,6))

def test_partial_id_collision_does_not_write_anything(client,dataset,tmp_path):
    store=client.app.state.store;id=prepare_entries(dataset,date(2026,12,6))[3][0]
    store.create({'id':id,'version':0,'status':'draft','extraction':None,'nutrition':{}})
    with pytest.raises(ValueError):seed_demo(store,dataset,date(2026,12,6),apply=True,backup_dir=tmp_path)
    with store.engine.connect() as connection:
        assert not connection.execute(select(records.c.id)).all()
        assert len(connection.execute(select(conversations.c.id)).all())==1
