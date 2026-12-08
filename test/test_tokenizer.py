import unittest

from tokenizer import tokenize


class TokenizerTests(unittest.TestCase):
    # basic token types
    def test_basic_tokens(self):
        self.assertEqual(tokenize("<html>")[0].kind, "OPENING_TAG")
        self.assertEqual(tokenize("</html>")[0].kind, "CLOSING_TAG")
        self.assertEqual(tokenize("Hello World")[0].kind, "TEXT")
        self.assertEqual(tokenize("<!-- comment -->")[0].kind, "COMMENT")
        self.assertEqual(tokenize("<!DOCTYPE html>")[0].kind, "DOCTYPE")

    def test_empty_string(self):
        self.assertEqual(tokenize(""), [])

    def test_greater_than_inside_quotes(self):
        tokens = tokenize('<p title="3 > 2">Hello</p>')
        self.assertEqual(tokens[0].kind, "OPENING_TAG")
        self.assertEqual(tokens[0].text, '<p title="3 > 2">')

    # quotes in attributes
    def test_double_quotes(self):
        toks = tokenize('<p title="hello">')
        self.assertEqual(toks[0].kind, "OPENING_TAG")

    def test_single_quotes(self):
        toks = tokenize("<p title='hello'>")
        self.assertEqual(toks[0].kind, "OPENING_TAG")

    # stuff that should raise ValueError
    def test_bad_attributes(self):
        with self.assertRaises(ValueError):
            tokenize("<p title=hello>")

        with self.assertRaises(ValueError):
            tokenize("<p title=>")

    def test_broken_tags_and_comments(self):
        with self.assertRaises(ValueError):
            tokenize("<!-- unfinished comment")

        with self.assertRaises(ValueError):
            tokenize("<html")

        with self.assertRaises(ValueError):
            tokenize('</p class="test">')

        with self.assertRaises(ValueError):
            tokenize("</>")
    def test_attributes_must_be_separated(self):
        with self.assertRaises(ValueError):
            tokenize('<p title="Hello"class="main">')

    def test_invalid_tag_name(self):
        with self.assertRaises(ValueError):
            tokenize("<p!>")

    def test_unquoted_attribute(self):
        with self.assertRaises(ValueError):
            tokenize("<p title=hello>")

    def test_valid_tag_with_number(self):
        tokens = tokenize("<h1>Hello</h1>")
        self.assertEqual(tokens[0].kind, "OPENING_TAG")
        self.assertEqual(tokens[1].kind, "TEXT")
        self.assertEqual(tokens[2].kind, "CLOSING_TAG")


if __name__ == "__main__":
    unittest.main()