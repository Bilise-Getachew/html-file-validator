import unittest

from validator import validate


class ValidatorTests(unittest.TestCase):
    def test_valid_page(self):
        doc = """<!DOCTYPE html>
<html>
<head>
    <title>My Page</title>
</head>
<body>
    <p>Hello World</p>
    <br>
</body>
</html>"""
        self.assertIsNone(validate(doc))

    # missing required structure
    def test_missing_parts(self):
        # no doctype
        with self.assertRaises(ValueError):
            validate("<html><head></head><body></body></html>")

        # no head
        with self.assertRaises(ValueError):
            validate("<!DOCTYPE html><html><body></body></html>")

        # no body
        with self.assertRaises(ValueError):
            validate("<!DOCTYPE html><html><head></head></html>")

    # bad nesting, unclosed tags, or stray text
    def test_invalid_markup(self):
        # wrong closing tag
        bad_close = """<!DOCTYPE html>
<html>
<head></head>
<body>
    <p>Hello</div>
</body>
</html>"""
        with self.assertRaises(ValueError):
            validate(bad_close)

        # unclosed <p>
        unclosed = """<!DOCTYPE html>
<html>
<head></head>
<body>
    <p>Hello
</body>
</html>"""
        with self.assertRaises(ValueError):
            validate(unclosed)

        # body nested inside head
        nested_body = """<!DOCTYPE html>
<html>
<head>
    <body></body>
</head>
<body></body>
</html>"""
        with self.assertRaises(ValueError):
            validate(nested_body)

        # text after closing </html>
        extra_text = """<!DOCTYPE html>
<html>
<head></head>
<body></body>
</html>
Hello"""
        with self.assertRaises(ValueError):
            validate(extra_text)


if __name__ == "__main__":
    unittest.main()