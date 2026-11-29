import unittest
from extended_metrics import score
from annotation.agreement import agreement
class MetricsTests(unittest.TestCase):
 def test_duplicate_entity_and_wrong_quantity(self):
  g={'intent':'meal_log','foods':[{'name':'apple','quantity':2,'unit':'count'}],'workouts':[]}
  p={'intent':'meal_log','foods':[{'name':'apple','quantity':3,'unit':'count'},{'name':'apple','quantity':1,'unit':'count'}],'workouts':[]}
  out=score([{'id':'x','prediction':p,'valid_output':True}],{'x':{'expected':g}})
  self.assertEqual(out['entity_name_micro']['tp'],1);self.assertEqual(out['entity_name_micro']['fp'],1);self.assertEqual(out['quantity_name_unit_link_accuracy'],0)
 def test_blank_review_rejected(self):
  with self.assertRaises(ValueError):agreement([{'id':'x','label':None}],[{'id':'x','label':None}])
 def test_agreement_known(self):
  a=[{'id':str(i),'label':{'intent':x}} for i,x in enumerate(['meal_log','history','meal_log','history'])]
  b=[{'id':str(i),'label':{'intent':x}} for i,x in enumerate(['meal_log','history','history','history'])]
  r=agreement(a,b);self.assertEqual(r['intent_agreement'],.75);self.assertEqual(r['intent_cohen_kappa'],.5)
if __name__=='__main__':unittest.main()
