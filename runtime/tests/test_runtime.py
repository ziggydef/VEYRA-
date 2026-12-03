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

    def test_native_output_and_assignment(self):
        self.assertEqual(self.run_source('let name = "Вейра"\nsay name\n'), "Вейра\n")

    def test_arithmetic_precedence(self):
        self.assertEqual(self.run_source("say 10 + 2 * 3\n"), "16\n")

    def test_if_else(self):
        source = 'when 2 > 1 then\n    say "true"\nelse\n    say "false"\nend\n'
        self.assertEqual(self.run_source(source), "true\n")

    def test_repeat(self):
        self.assertEqual(self.run_source('repeat 3 times\n    say "!"\nend\n'), "!\n!\n!\n")

    def test_function(self):
        source = "fn add(a, b)\n    return a + b\nend\nsay add(2, 3)\n"
        self.assertEqual(self.run_source(source), "5\n")

    def test_list_and_loop(self):
        source = "let values = [4, 5]\neach item in values\n    say item\nend\n"
        self.assertEqual(self.run_source(source), "4\n5\n")

    def test_unknown_name_is_helpful(self):
        with self.assertRaisesRegex(VeyraError, "not найдено"):
            Interpreter().run("say missing_name\n")


if __name__ == "__main__":
    unittest.main()
