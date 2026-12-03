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
        self.assertEqual(self.run_source('let имя = "Вейра"\nскажи имя\n'), "Вейра\n")

    def test_arithmetic_precedence(self):
        self.assertEqual(self.run_source("say 10 + 2 * 3\n"), "16\n")

    def test_if_else(self):
        source = 'when 2 > 1 then\n    say "true"\nиначе\n    say "false"\nвсё\n'
        self.assertEqual(self.run_source(source), "true\n")

    def test_repeat(self):
        self.assertEqual(self.run_source('repeat 3 times\n    say "!"\nвсё\n'), "!\n!\n!\n")

    def test_function(self):
        source = "fn сложи(а, б)\n    return а + б\nвсё\nскажи сложи(2, 3)\n"
        self.assertEqual(self.run_source(source), "5\n")

    def test_list_and_loop(self):
        source = "let числа = [4, 5]\nдля number in числа\n    say number\nвсё\n"
        self.assertEqual(self.run_source(source), "4\n5\n")

    def test_unknown_name_is_helpful(self):
        with self.assertRaisesRegex(VeyraError, "not найдено"):
            Interpreter().run("say потеряшка\n")


if __name__ == "__main__":
    unittest.main()
