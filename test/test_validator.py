import unittest

from validator import validate


class ValidatorTests(unittest.TestCase):
    # valid documents and edge cases that should pass
    def test_valid_documents(self):
        page = """<!DOCTYPE html>
<html>
<head>
    <title>My Page</title>
</head>
<body>
    <p>Hello World</p>
    <br>
</body>
</html>"""
        self.assertIsNone(validate(page))

        upper = """<!DOCTYPE html>
<HTML>
<HEAD></HEAD>
<BODY><P>Hello</P></BODY>
</HTML>"""
        self.assertIsNone(validate(upper))

        voids = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <link href="style.css">
</head>
<body>
    <img src="photo.png"/>
    <br>
    <hr/>
</body>
</html>"""
        self.assertIsNone(validate(voids))

        with_comments = """<!-- Before document -->
<!DOCTYPE html>
<html>
<!-- Between root and head -->
<head></head>
<!-- Between head and body -->
<body>Hello</body>
</html>
<!-- After document -->"""
        self.assertIsNone(validate(with_comments))

    def test_line_number_in_error(self):
        # <p> opens on line 5 and never closes
        doc = """<!DOCTYPE html>
<html>
<head></head>
<body>
    <p>Hello"""
        with self.assertRaisesRegex(ValueError, "Line 5"):
            validate(doc)

    # missing required structure
    def test_missing_parts(self):
        # no doctype
        with self.assertRaises(ValueError):
            validate("<html><head></head><body></body></html>")

        # duplicate doctype
        with self.assertRaises(ValueError):
            validate("<!DOCTYPE html>\n<!DOCTYPE html>\n<html><head></head><body></body></html>")

        # no head
        with self.assertRaises(ValueError):
            validate("<!DOCTYPE html><html><body></body></html>")

        # no body
        with self.assertRaises(ValueError):
            validate("<!DOCTYPE html><html><head></head></html>")

    # bad order, extra children, bad nesting, or stray text
    def test_invalid_markup(self):
        # head and body swapped
        wrong_order = """<!DOCTYPE html>
<html>
<body></body>
<head></head>
</html>"""
        with self.assertRaises(ValueError):
            validate(wrong_order)

        # extra element directly inside <html>
        extra_child = """<!DOCTYPE html>
<html>
<head></head>
<body></body>
<div></div>
</html>"""
        with self.assertRaises(ValueError):
            validate(extra_child)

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