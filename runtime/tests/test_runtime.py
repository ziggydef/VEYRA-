import io
import unittest
from contextlib import redirect_stdout

from runtime.veyra import Interpreter, VeyraError


class InterpreterTests(unittest.TestCase):
    def run_source(self, source):
        output = io.StringIO()
        with redirect_stdout(output):
            Interpreter().run(source)
        return output.getvalue()

    def test_print_and_assignment(self):
        self.assertEqual(self.run_source('name = "Veyra"\nprint(name)\n'), "Veyra\n")

    def test_arithmetic_precedence(self):
        self.assertEqual(self.run_source("print(10 + 2 * 3)\n"), "16\n")

    def test_if_else(self):
        self.assertEqual(self.run_source('if 2 > 1:\n    print("yes")\nelse:\n    print("no")\n'), "yes\n")

    def test_function(self):
        self.assertEqual(self.run_source("fn add(a, b):\n    return a + b\nprint(add(2, 3))\n"), "5\n")

    def test_unknown_name_is_helpful(self):
        with self.assertRaisesRegex(VeyraError, "I don't know a name"):
            Interpreter().run("print(missing)\n")


if __name__ == "__main__":
    unittest.main()
