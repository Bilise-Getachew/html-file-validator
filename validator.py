
from stack import Stack
from tokenizer import tokenize


# Tags that do not need closing tags
VOID_TAGS = {"br", "hr", "img", "meta", "link", "input"}


def get_tag_name(tag_text):
    # Remove < > and an optional leading /
    inner = tag_text[1:-1].strip()

    if inner.startswith("/"):
        inner = inner[1:].strip()

    parts = inner.split()

    if not parts:
        return ""

    return parts[0].rstrip("/").lower()


def validate(html):
    tokens = tokenize(html)
    stack = Stack()

    seen_doctype = False
    seen_html = False
    closed_html = False
    seen_head = False
    seen_body = False

    html_child_count = 0

    for tok in tokens:
        line = tok.line_num

        # Comments are allowed between elements
        if tok.kind == "COMMENT":
            continue

        # Check text
        if tok.kind == "TEXT":

            # Ignore whitespace
            if not tok.text.strip():
                continue

            # Text cannot appear outside the root
            if stack.is_empty():
                raise ValueError(
                    f"Line {line}: Text not allowed outside <html>"
                )

            # Text cannot appear directly inside html
            if stack.peek()["name"] == "html":
                raise ValueError(
                    f"Line {line}: Text not allowed directly inside <html>"
                )

            # Text after the root has closed is invalid
            if closed_html:
                raise ValueError(
                    f"Line {line}: Text not allowed after </html>"
                )

            continue

        # Check DOCTYPE
        if tok.kind == "DOCTYPE":

            if seen_doctype:
                raise ValueError(
                    f"Line {line}: Duplicate DOCTYPE"
                )

            if seen_html:
                raise ValueError(
                    f"Line {line}: DOCTYPE must appear before <html>"
                )

            if closed_html:
                raise ValueError(
                    f"Line {line}: DOCTYPE cannot appear after </html>"
                )

            if tok.text.strip().lower() != "<!doctype html>":
                raise ValueError(
                    f"Line {line}: Expected <!DOCTYPE html>"
                )

            seen_doctype = True
            continue

        # Check opening tags
        if tok.kind == "OPENING_TAG":

            tag = get_tag_name(tok.text)
            is_self_closing = tok.text.rstrip().endswith("/>")

            if closed_html:
                raise ValueError(
                    f"Line {line}: Element found after </html>"
                )

            # The html root
            if tag == "html":

                if not seen_doctype:
                    raise ValueError(
                        f"Line {line}: Missing DOCTYPE before <html>"
                    )

                if seen_html:
                    raise ValueError(
                        f"Line {line}: Only one <html> root is allowed"
                    )

                if not stack.is_empty():
                    raise ValueError(
                        f"Line {line}: <html> cannot be inside another tag"
                    )

                if is_self_closing:
                    raise ValueError(
                        f"Line {line}: <html> needs a closing tag"
                    )

                seen_html = True

                stack.push({
                    "name": "html",
                    "line": line
                })

                continue

            # Head and body must be direct children of html
            if tag in ("head", "body"):

                if stack.is_empty() or stack.peek()["name"] != "html":
                    raise ValueError(
                        f"Line {line}: <{tag}> must be directly inside <html>"
                    )

                if tag == "head":

                    if seen_head:
                        raise ValueError(
                            f"Line {line}: Only one <head> is allowed"
                        )

                    if html_child_count != 0:
                        raise ValueError(
                            f"Line {line}: <head> must be the first child of <html>"
                        )

                    seen_head = True

                else:

                    if not seen_head:
                        raise ValueError(
                            f"Line {line}: <body> cannot come before <head>"
                        )

                    if seen_body:
                        raise ValueError(
                            f"Line {line}: Only one <body> is allowed"
                        )

                    if html_child_count != 1:
                        raise ValueError(
                            f"Line {line}: <body> must be the second child of <html>"
                        )

                    seen_body = True

                if is_self_closing:
                    raise ValueError(
                        f"Line {line}: <{tag}> needs a closing tag"
                    )

                html_child_count += 1

                stack.push({
                    "name": tag,
                    "line": line
                })

                continue

            # No other element can be directly inside html
            if stack.is_empty():
                raise ValueError(
                    f"Line {line}: Tag found outside <html> root"
                )

            if stack.peek()["name"] == "html":
                raise ValueError(
                    f"Line {line}: Only <head> and <body> are allowed directly inside <html>"
                )

            # Structural tags cannot appear inside other elements
            if tag in ("html", "head", "body"):
                raise ValueError(
                    f"Line {line}: <{tag}> is not allowed here"
                )

            # Void elements do not need to be pushed onto the stack
            if tag in VOID_TAGS:
                continue

            # Ordinary elements must have closing tags
            if is_self_closing:
                raise ValueError(
                    f"Line {line}: Expected explicit closing tag for <{tag}>"
                )

            stack.push({
                "name": tag,
                "line": line
            })

            continue

        # Check closing tags
        if tok.kind == "CLOSING_TAG":

            tag = get_tag_name(tok.text)

            if tag in VOID_TAGS:
                raise ValueError(
                    f"Line {line}: Void tag <{tag}> cannot have a closing tag"
                )

            if stack.is_empty():
                raise ValueError(
                    f"Line {line}: Unexpected closing tag </{tag}>"
                )

            top = stack.peek()

            # Closing tags must match the most recently opened tag
            if top["name"] != tag:
                raise ValueError(
                    f"Line {line}: Expected </{top['name']}>, found </{tag}>"
                )

            stack.pop()

            # Check when html closes
            if tag == "html":

                if not seen_head or not seen_body:
                    raise ValueError(
                        f"Line {line}: <html> must contain both <head> and <body>"
                    )

                if html_child_count != 2:
                    raise ValueError(
                        f"Line {line}: <html> must have exactly two element children"
                    )

                closed_html = True

            continue

    # Check for unclosed tags
    if not stack.is_empty():

        top = stack.peek()

        raise ValueError(
            f"Line {top['line']}: Unclosed tag <{top['name']}>"
        )

    # Check required document structure
    if not seen_doctype:
        raise ValueError(
            "Line 1: Missing <!DOCTYPE html>"
        )

    if not seen_html:
        raise ValueError(
            "Line 1: Missing <html> root"
        )

    if not seen_head:
        raise ValueError(
            "HTML is missing the <head> element"
        )

    if not seen_body:
        raise ValueError(
            "HTML is missing the <body> element"
        )

    if not closed_html:
        raise ValueError(
            "HTML root was not closed"
        )

    return None
