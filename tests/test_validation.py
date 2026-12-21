"""Mutation tests for coverage and preservation; no changes to real language files."""
import importlib.util,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('validation',Path(__file__).resolve().parents[1]/'scripts/validate.py')
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
class ValidationTests(unittest.TestCase):
 def test_mutations(self):
  with tempfile.TemporaryDirectory(prefix='tinykin-validator-') as tmp:
   root=Path(tmp);(root/'local').mkdir();(root/'nb').mkdir()
   (root/'local/entries.json').write_text(json.dumps([{'id':'test','type':0,'en':'Press <input="Jump">\n{0}'}]))
   with patch.object(v,'ROOT',root):
    for text,valid in [('Trykk <input="Jump">\n{0}',True),('Trykk\n{0}',False),('Trykk <input="Jump"> {0}',False),('Trykk {0}\n<input="Jump">',False),('',False)]:
     (root/'nb/test.json').write_text(json.dumps({'test':text}))
     self.assertEqual(not v.validate(True)['errors'],valid,text)
    for raw in ['{}','{"unknown":"tekst"}','{"test":"a","test":"b"}']:
     (root/'nb/test.json').write_text(raw)
     self.assertTrue(v.validate(True)['errors'],raw)
if __name__=='__main__':unittest.main()
