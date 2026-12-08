import unittest

from validator import validate


class ValidatorTests(unittest.TestCase):
    # stuff that should pass validation
    def test_valid_docs(self):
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

        # uppercase tags
        upper = """<!DOCTYPE html>
<HTML>
<HEAD></HEAD>
<BODY><P>Hello</P></BODY>
</HTML>"""
        self.assertIsNone(validate(upper))

        # void tags with and without /
        voids = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <link href="style.css">
</head>
<body>
    <img src="photo.png"/>
    <input type="text">
    <input type="submit"/>
    <br>
    <hr/>
</body>
</html>"""
        self.assertIsNone(validate(voids))

        # comments before, inside, and after
        commented = """<!-- Before document -->
<!DOCTYPE html>
<html>
<!-- Between root and head -->
<head></head>
<!-- Between head and body -->
<body>Hello</body>
</html>
<!-- After document -->"""
        self.assertIsNone(validate(commented))

    def test_error_messages_and_lines(self):
        # <p> opens on line 5 and never closes
        unclosed_p = """<!DOCTYPE html>
<html>
<head></head>
<body>
    <p>Hello"""
        with self.assertRaisesRegex(ValueError, "Line 5"):
            validate(unclosed_p)

        # mismatched tag message on line 5
        mismatched = """<!DOCTYPE html>
<html>
<head></head>
<body>
    <p>Hello</div>
</body>
</html>"""
        with self.assertRaisesRegex(
            ValueError,
            r"Line 5: Expected </p>, found </div>"
        ):
            validate(mismatched)

    # missing or duplicate structure
    def test_missing_parts(self):
        # no doctype
        with self.assertRaises(ValueError):
            validate("<html><head></head><body></body></html>")

        # two doctypes
        with self.assertRaises(ValueError):
            validate(
                "<!DOCTYPE html>\n<!DOCTYPE html>\n"
                "<html><head></head><body></body></html>"
            )

        # missing head
        with self.assertRaises(ValueError):
            validate("<!DOCTYPE html><html><body></body></html>")

        # missing body
        with self.assertRaises(ValueError):
            validate("<!DOCTYPE html><html><head></head></html>")

    # bad ordering, extra children, nesting, or stray text
    def test_invalid_markup(self):
        # body before head
        wrong_order = """<!DOCTYPE html>
<html>
<body></body>
<head></head>
</html>"""
        with self.assertRaises(ValueError):
            validate(wrong_order)

        # extra tag directly under <html>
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

        # <body> inside <head>
        nested_body = """<!DOCTYPE html>
<html>
<head>
    <body></body>
</head>
<body></body>
</html>"""
        with self.assertRaises(ValueError):
            validate(nested_body)

        # text after </html>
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