import pathlib
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from veyra_plus import VeyraPlusInterpreter


class VeyraPlusTests(unittest.TestCase):
    def run_source(self, source):
        output = StringIO()
        with redirect_stdout(output):
            VeyraPlusInterpreter().run(source)
        return output.getvalue()

    def test_for_range_and_plus_equals(self):
        source = """let total = 0
for i in range(1, 6)
    total += i
end
say total
"""
        self.assertEqual(self.run_source(source), "15\\n")

    def test_compound_operators_and_increment(self):
        source = """let value = 5
value *= 3
value -= 2
value++
say value
"""
        self.assertEqual(self.run_source(source), "14\\n")

    def test_collection_helpers(self):
        source = """let items = [3, 1]
append(items, 2)
say join(",", sorted(items))
say pop(items)
"""
        self.assertEqual(self.run_source(source), "1,2,3\\n2\\n")

    def test_math_and_strings(self):
        source = """say sqrt(81)
say join("-", split("veyra language"))
say sum([1, 2, 3])
"""
        self.assertEqual(self.run_source(source), "9.0\\nveyra-language\\n6\\n")

    def test_python_interop_and_shared_globals(self):
        source = """use math
python
    answer = math.sqrt(144)
    import json
    encoded = json.dumps({"ok": True})
end
say python_eval("answer")
say python_eval("encoded")
"""
        self.assertEqual(self.run_source(source), "12.0\\n{\\"ok\\": true}\\n")

    def test_python_block_can_use_veyra_variables(self):
        source = """let label = "VEYRA"
python
    result = label.lower() + " runtime"
end
say python_eval("result")
"""
        self.assertEqual(self.run_source(source), "veyra runtime\\n")

    def test_file_helpers(self):
        with tempfile.TemporaryDirectory() as folder:
            target = str(pathlib.Path(folder) / "sample.txt")
            source = f'''say write_file("{target}", "hello")
say read_file("{target}")
say file_exists("{target}")
'''
            self.assertEqual(self.run_source(source), f"{target}\\nhello\\nTrue\\n")


if __name__ == "__main__":
    unittest.main()
