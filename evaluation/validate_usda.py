"""Live-source arithmetic check; food choices reviewed separately, never auto-confirmed."""
import json,sys
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from dotenv import load_dotenv
import nutrition
ROOT=Path(__file__).resolve().parents[1]
def run():
 (ROOT/'evaluation/results').mkdir(parents=True,exist_ok=True)
 load_dotenv(ROOT/'backend/.env');rows=[]
 for fdc in [2707710,2709224,171477]:
  try:
   data=nutrition.detail(fdc)
   for grams in [50,100,175]:
    got=nutrition.calculate(data,grams=grams);expected={}
    for name,ids,unit in [('kcal',[1008,2048,2047],'kcal'),('protein_g',[1003],'g'),('carbs_g',[1005],'g'),('fat_g',[1004],'g')]:
     chosen=None
     for id in ids:
      matches=[n for n in data['foodNutrients'] if n.get('nutrient',{}).get('id')==id and n.get('amount') is not None]
      if matches:chosen=matches[-1];break
     expected[name]=float((Decimal(str(chosen['amount']))*Decimal(grams)/100).quantize(Decimal('.001'),rounding=ROUND_HALF_UP)) if chosen and chosen['nutrient']['unitName'].lower()==unit else None
    # Allow one last-digit rounding difference at exact ties.
    passed=all(got['nutrients'][k]==v if v is None else got['nutrients'][k] is not None and abs(got['nutrients'][k]-v)<=.001001 for k,v in expected.items())
    rows.append({'fdc_id':fdc,'description':data['description'],'grams':grams,'expected':expected,'actual':got['nutrients'],'passed':passed})
   (ROOT/f'evaluation/results/usda_{fdc}.json').write_text(json.dumps(data,indent=2)+'\n')
  except Exception as exc:rows.append({'fdc_id':fdc,'passed':False,'error':type(exc).__name__})
 out={'scope':'Three AI-selected source descriptions, three gram weights each. Decimal reference arithmetic, tolerance 0.001 kcal/g for rounding ties. Not independent human matching or dietary accuracy validation. Search failures are separately retained in usda_search.json.','rows':rows}
 (ROOT/'evaluation/results/usda_arithmetic.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':run()
