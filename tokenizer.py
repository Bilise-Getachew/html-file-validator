
class Token:
    def __init__(self, kind, text, line_num):
        self.kind = kind
        self.text = text
        self.line_num = line_num

    def __repr__(self):
        return f"Token({self.kind}, {self.text!r}, line={self.line_num})"


def find_closing_bracket(html, start_idx, line):
    active_quote = None
    i = start_idx

    while i < len(html):
        ch = html[i]

        # Ignore '>' inside quoted attribute values
        if active_quote is not None:
            if ch == active_quote:
                active_quote = None

        elif ch == '"' or ch == "'":
            active_quote = ch

        elif ch == ">":
            return i

        i += 1

    raise ValueError(f"Line {line}: Missing '>' before end of file")


def validate_tag_name(tag_name, line):
    # A tag name must start with a letter
    if not tag_name or not tag_name[0].isalpha():
        raise ValueError(f"Line {line}: Invalid tag name")

    # Remaining characters can be letters, numbers, hyphens,
    # underscores, or colons
    if not all(
        ch.isalnum() or ch in "-_:"
        for ch in tag_name
    ):
        raise ValueError(f"Line {line}: Invalid tag name")


def validate_attributes(tag_text, line):
    content = tag_text[1:-1].strip()

    # Remove the tag name
    parts = content.split(None, 1)
    tag_name = parts[0]

    # Check the tag name
    validate_tag_name(tag_name.rstrip("/"), line)

    # A tag without attributes is valid
    if len(parts) == 1:
        return

    attributes = parts[1].strip()

    # Remove the self-closing slash if it is correctly placed
    if attributes.endswith("/"):
        if not tag_text.rstrip().endswith("/>"):
            raise ValueError(
                f"Line {line}: Invalid self-closing tag syntax"
            )

        attributes = attributes[:-1].rstrip()
    i = 0

    while i < len(attributes):

        # Skip spaces between attributes
        while i < len(attributes) and attributes[i].isspace():
            i += 1

        if i >= len(attributes):
            break

        # Read the attribute name
        start = i

        while (
            i < len(attributes)
            and not attributes[i].isspace()
            and attributes[i] != "="
        ):
            i += 1

        if start == i:
            raise ValueError(f"Line {line}: Invalid attribute")

        attribute_name = attributes[start:i]

        # Attribute names cannot contain these characters
        if not all(
            ch.isalnum() or ch in "-_:"
            for ch in attribute_name
        ):
            raise ValueError(f"Line {line}: Invalid attribute name")

        # Skip spaces before =
        while i < len(attributes) and attributes[i].isspace():
            i += 1

        # Every attribute must have =
        if i >= len(attributes) or attributes[i] != "=":
            raise ValueError(f"Line {line}: Attribute must have a value")

        i += 1

        # Skip spaces after =
        while i < len(attributes) and attributes[i].isspace():
            i += 1

        # Attribute value must start with a quote
        if i >= len(attributes) or attributes[i] not in ("'", '"'):
            raise ValueError(f"Line {line}: Attribute value must be quoted")

        quote = attributes[i]
        i += 1

        # Find the matching closing quote
        while i < len(attributes) and attributes[i] != quote:
            i += 1

        if i >= len(attributes):
            raise ValueError(f"Line {line}: Unclosed attribute value")

        i += 1

        # Another attribute must be separated by whitespace
        if i < len(attributes) and not attributes[i].isspace():
            raise ValueError(
                f"Line {line}: Attributes must be separated by spaces"
            )


def tokenize(html):
    result = []
    pos = 0
    line = 1
    n = len(html)

    while pos < n:

        # Plain text outside of tags
        if html[pos] != "<":
            start = pos
            start_line = line

            while pos < n and html[pos] != "<":
                if html[pos] == "\n":
                    line += 1
                pos += 1

            text = html[start:pos]

            if text:
                result.append(Token("TEXT", text, start_line))

            continue

        # Comments: <!-- ... -->
        if html.startswith("<!--", pos):
            start_line = line

            end_comment = html.find("-->", pos + 4)

            if end_comment == -1:
                raise ValueError(
                    f"Unclosed comment starting on line {start_line}"
                )

            text = html[pos:end_comment + 3]

            line += text.count("\n")

            result.append(Token("COMMENT", text, start_line))

            pos = end_comment + 3

            continue

        # DOCTYPE
        if html[pos:pos + 9].lower() == "<!doctype":
            start_line = line

            end_tag = find_closing_bracket(html, pos, line)

            text = html[pos:end_tag + 1]

            line += text.count("\n")

            result.append(Token("DOCTYPE", text, start_line))

            pos = end_tag + 1

            continue

        # Opening or closing tags
        start_line = line

        if pos + 1 < n and html[pos + 1] == "/":

            if pos + 2 < n and html[pos + 2].isalpha():
                kind = "CLOSING_TAG"

            else:
                raise ValueError(f"Bad '<' on line {start_line}")

        elif pos + 1 < n and html[pos + 1].isalpha():
            kind = "OPENING_TAG"

        else:
            raise ValueError(f"Bad '<' on line {start_line}")

        end_tag = find_closing_bracket(html, pos, line)

        text = html[pos:end_tag + 1]

        if kind == "OPENING_TAG":

            # Check for an incorrectly placed self-closing slash
            if text.rstrip().endswith("/>"):
                tag_content = text[1:-2].rstrip()

                if tag_content.endswith("/"):
                    raise ValueError(
                        f"Line {start_line}: Invalid self-closing tag syntax"
                    )

            validate_attributes(text, start_line)

        elif kind == "CLOSING_TAG":

            closing_content = text[2:-1].strip()

            if (
                not closing_content
                or not closing_content[0].isalpha()
                or not all(
                    ch.isalnum() or ch in "-_:"
                    for ch in closing_content
                )
            ):
                raise ValueError(
                    f"Line {start_line}: Invalid closing tag"
                )

        line += text.count("\n")

        result.append(Token(kind, text, start_line))

        pos = end_tag + 1

    return result
