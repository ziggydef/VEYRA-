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
        self.assertEqual(self.run_source('пусть имя = "Вейра"\nскажи имя\n'), "Вейра\n")

    def test_arithmetic_precedence(self):
        self.assertEqual(self.run_source("скажи 10 + 2 * 3\n"), "16\n")

    def test_if_else(self):
        source = 'если 2 > 1 тогда\n    скажи "да"\nиначе\n    скажи "нет"\nвсё\n'
        self.assertEqual(self.run_source(source), "да\n")

    def test_repeat(self):
        self.assertEqual(self.run_source('повтори 3 раз\n    скажи "!"\nвсё\n'), "!\n!\n!\n")

    def test_function(self):
        source = "дело сложи(а, б)\n    верни а + б\nвсё\nскажи сложи(2, 3)\n"
        self.assertEqual(self.run_source(source), "5\n")

    def test_list_and_loop(self):
        source = "пусть числа = [4, 5]\nдля число в числа\n    скажи число\nвсё\n"
        self.assertEqual(self.run_source(source), "4\n5\n")

    def test_unknown_name_is_helpful(self):
        with self.assertRaisesRegex(VeyraError, "не найдено"):
            Interpreter().run("скажи потеряшка\n")


if __name__ == "__main__":
    unittest.main()
