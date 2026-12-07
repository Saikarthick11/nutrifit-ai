"""Install public, synthetic demo records without overwriting local entries."""
import argparse
from copy import deepcopy
from datetime import date,datetime,timezone
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo
from sqlalchemy import select
from models import Extraction
from storage import Store,records,conversations,preferences,favorites

DATASET=Path(__file__).resolve().parents[1]/'demo'/'insights-demo.json'

def prepare_entries(dataset,end):
    shift=end-date.fromisoformat(dataset['end'])
    prefix='demo-insights-'+end.strftime('%Y%m%d')+'-'
    prepared=[]
    for item in dataset['records']:
        extraction=deepcopy(item['extraction'])
        when=date.fromisoformat(extraction['date'])+shift
        extraction['date']=when.isoformat()
        extraction=Extraction.model_validate(extraction).model_dump(mode='json')
        if not extraction['notes'].startswith('DEMO DATA'):
            raise ValueError('Every sample must be labelled as demo data.')
        if item['slot'] not in ('breakfast','lunch','dinner','snack','workout'):
            raise ValueError('Invalid demo entry type.')
        id=prefix+str(when)+'-'+item['slot']
        nutrition=deepcopy(item['nutrition'])
        if extraction['intent']=='meal_log':
            if len(nutrition)!=len(extraction['foods']):raise ValueError('Demo meals require complete nutrition.')
            for value in nutrition.values():
                for key in ('kcal','protein_g','carbs_g','fat_g'):
                    number=value['nutrients'].get(key)
                    if not isinstance(number,(int,float)) or not 0<=number<100000:raise ValueError('Invalid demo nutrient.')
        prepared.append((id,when,extraction,nutrition))
    if len({row[0] for row in prepared})!=len(prepared):raise ValueError('Duplicate demo IDs.')
    return prepared

def seed_demo(store,dataset,end,apply=False,backup_dir=None):
    entries=prepare_entries(dataset,end)
    result={'start':str(end-(date.fromisoformat(dataset['end'])-date.fromisoformat(dataset['start']))),'end':str(end),'add':0,'skip':0,'applied':apply}
    with store.engine.begin() as connection:
        pending=[]
        for row in entries:
            id=row[0]
            record=connection.execute(select(records.c.id).where(records.c.id==id)).scalar_one_or_none()
            state=connection.execute(select(conversations.c.state).where(conversations.c.id==id)).scalar_one_or_none()
            if record and state:
                if not (state.get('extraction') or {}).get('notes','').startswith('DEMO DATA'):
                    raise ValueError('A demo ID belongs to an unrelated record; nothing was changed.')
                result['skip']+=1
            elif record or state:raise ValueError('A partial demo ID exists; nothing was changed.')
            else:pending.append(row)
        result['add']=len(pending)
        if apply and pending:
            backup_dir=Path(backup_dir or Path(__file__).resolve().parents[1]/'backups')
            backup_dir.mkdir(parents=True,exist_ok=True)
            snapshot={table.name:[dict(r._mapping) for r in connection.execute(select(table))] for table in (records,conversations,preferences,favorites)}
            path=backup_dir/('before-demo-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'.json')
            with path.open('x') as handle:
                os.chmod(path,0o600)
                json.dump(snapshot,handle,indent=2,default=str)
            result['backup']=str(path)
            for id,when,extraction,nutrition in pending:
                state={'id':id,'version':1,'mode':'baseline','status':'confirmed','messages':[{'role':'assistant','content':'Synthetic demo record prepared for the presentation.'}],'extraction':extraction,'nutrition':nutrition,'missing_fields':[],'reply':'Synthetic demo entry saved to the journal.'}
                connection.execute(conversations.insert().values(id=id,version=1,state=state))
                connection.execute(records.insert().values(id=id,date=when,kind=extraction['intent'],payload={'extraction':extraction,'nutrition':nutrition}))
    return result

def main():
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).with_name('.env'))
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--end-date',type=date.fromisoformat,default=date(2026,12,6),help='Last demo day; default: 2026-12-06')
    parser.add_argument('--apply',action='store_true',help='Write records; otherwise preview counts only.')
    args=parser.parse_args()
    if args.end_date>datetime.now(ZoneInfo(os.getenv('APP_TIMEZONE','America/New_York'))).date():parser.error('Demo end date must not be in the future.')
    store=None
    try:
        dataset=json.loads(DATASET.read_text())
        store=Store()
        print(json.dumps(seed_demo(store,dataset,args.end_date,args.apply),indent=2))
    except Exception as exc:
        # Database/provider exception messages may contain credentials.
        print('Demo setup failed ('+type(exc).__name__+'). Check the database connection and dataset; credentials are never printed.')
        raise SystemExit(1) from None
    finally:
        if store:store.engine.dispose()

if __name__=='__main__':main()
