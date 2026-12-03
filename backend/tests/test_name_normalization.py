from datetime import date
import pytest
from extraction import normalize_names, baseline
from models import Extraction

@pytest.mark.parametrize('raw,expected', [('run','running'),('ran','running'),('walked','walking'),('cycled','cycling'),('swam','swimming')])
def test_activity_aliases(raw,expected):
    original = Extraction(intent='workout_log',date=date(2026,11,25),workouts=[{'name':raw,'duration_minutes':30}])
    result = normalize_names(original)
    assert result.workouts[0].name == expected
    assert result.workouts[0].duration_minutes == 30 and result.date == original.date
    assert original.workouts[0].name == raw

@pytest.mark.parametrize('raw,expected', [('apples','apple'),('bananas','banana'),('egg','eggs'),(' APPLES ','apple')])
def test_food_aliases_preserve_portions(raw,expected):
    original = Extraction(intent='meal_log',foods=[{'name':raw,'quantity':2,'unit':'count'}])
    result = normalize_names(original)
    assert result.foods[0].name == expected
    assert result.foods[0].quantity == 2 and result.foods[0].unit == 'count'
    assert result.date is None

@pytest.mark.parametrize('name', ['fried eggs','apple pie','chicken fried rice','green apples'])
def test_preparation_and_dish_identity_unchanged(name):
    original=Extraction(intent='meal_log',foods=[{'name':name}])
    assert normalize_names(original)==original

@pytest.mark.parametrize('name', ['trail running','weight training','strength training'])
def test_distinct_workouts_unchanged(name):
    original=Extraction(intent='workout_log',workouts=[{'name':name}])
    assert normalize_names(original)==original

def test_baseline_uses_same_convention():
    result=baseline('I ate 2 apples today',date(2026,11,25))
    assert result.foods[0].name=='apple'
    assert normalize_names(result)==result


def test_countable_missing_quantity_does_not_need_unit_question():
    from extraction import normalize_names
    from models import Extraction, Food, Workout
    result=normalize_names(Extraction(intent='meal_log',foods=[Food(name='eggs'),Food(name='milk'),Food(name='eggs',quantity=100,unit='grams')]))
    assert result.foods[0].unit=='count' and result.foods[0].quantity is None
    assert result.foods[1].unit is None
    assert result.foods[2].unit=='grams'
    result=normalize_names(Extraction(intent='workout_log',workouts=[Workout(name='hiking session',duration_minutes=30),Workout(name='custom session')]))
    assert result.workouts[0].name=='hiking'
    assert result.workouts[1].name=='custom session'


@pytest.mark.parametrize('name',['avocado toast with honey','avacado toast with honey','toast with avocado and honey'])
def test_explicit_toast_toppings_are_separate_and_not_assigned_bread_quantity(name):
    source=Extraction(intent='meal_log',foods=[{'name':name,'quantity':2,'unit':'slices'}])
    result=normalize_names(source)
    assert [f.name for f in result.foods]==['toast','avocado','honey']
    assert result.foods[0].quantity==2 and result.foods[0].unit=='slices'
    assert all(f.quantity is None and f.unit is None for f in result.foods[1:])
    assert source.foods[0].name==name
    assert normalize_names(result)==result


def test_topping_split_does_not_invent_restaurant_ingredients_or_duplicate_explicit_toppings():
    source=Extraction(intent='meal_log',foods=[{'name':'kung pao chicken from Panda Express','quantity':1,'unit':'serving'},{'name':'toast','quantity':2,'unit':'slices'},{'name':'honey','quantity':1,'unit':'teaspoons'}])
    assert normalize_names(source)==source


def test_baseline_recognizes_honey_and_avocado_separately():
    e=baseline('I ate 2 slices toast with avocado and 1 teaspoon honey today',date(2026,12,3))
    assert [f.name for f in e.foods]==['toast','avocado','honey']
    assert e.foods[-1].quantity==1 and e.foods[-1].unit=='teaspoons'
