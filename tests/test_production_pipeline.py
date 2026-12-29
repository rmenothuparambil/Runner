import pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"production"))
from render_comfyui import validate_manifest,set_input
class PipelineTests(unittest.TestCase):
 def test_empty_shots_rejected(self):
  with self.assertRaises(ValueError): validate_manifest({"shots":[]})
 def test_required_fields(self):
  with self.assertRaises(ValueError): validate_manifest({"shots":[{"id":"x","image":"x.png"}]})
 def test_valid_shot(self):
  self.assertEqual(validate_manifest({"shots":[{"id":"x","image":"x.png","prompt":"pan"}]})[0]["id"],"x")
 def test_api_node_input_updated(self):
  graph={"12":{"class_type":"LoadImage","inputs":{"image":"old.png"}}}; set_input(graph,"12","image","new.png","image"); self.assertEqual(graph["12"]["inputs"]["image"],"new.png")
 def test_missing_node_fails(self):
  with self.assertRaises(ValueError): set_input({},"99","text","x","prompt")
if __name__=="__main__": unittest.main()
