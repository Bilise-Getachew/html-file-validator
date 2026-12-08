# HTML File Validator

## 1. Introduction

This is a Python command-line program that checks whether an HTML file follows the rules given in the Data Structures and Algorithms assignment.

The main idea of this project is to use a **Stack data structure** to check whether HTML tags are opened and closed in the correct order.

For example, if a `<p>` tag is opened, it must be closed with `</p>`. The program also checks the document structure, attributes, comments, and other HTML rules.

## 2. Technologies Used

- Python 3
- Python lists (used to implement the Stack)
- Python file handling
- Python unittest (for testing)

## 3. Project Structure

```text
html-file-validator/
│
├── examples/
│   ├── valid.html
│   ├── valid_2.html
│   ├── valid_3.html
│   ├── valid_4.html
│   ├── invalid.html
│   ├── invalid_2.html
│   └── ...
│
├── test/
│   ├── test_stack.py
│   ├── test_tokenizer.py
│   └── test_validator.py
│
├── main.py
├── stack.py
├── tokenizer.py
├── validator.py
├── README.md
└── .gitignore
```

## 4. Description of the Files

**stack.py**

Contains the Stack class. It uses a Python list to implement four basic operations:

- `push()` – adds an item to the stack.
- `pop()` – removes the last item.
- `peek()` – checks the last item without removing it.
- `is_empty()` – checks whether the stack is empty.

**tokenizer.py**

Reads the HTML source and separates it into different tokens, such as opening tags, closing tags, text, comments, and DOCTYPE. It also tracks the line number of each token and checks for malformed markup.

**validator.py**

Checks whether the HTML follows the assignment rules. It uses the Stack to keep track of opened tags and makes sure they are closed in the correct order.

**main.py**

This is the main file used to run the program. It reads the HTML file path from the command line, passes the file content to the validator, and displays the result.

**test/**

Contains unit tests for the Stack, tokenizer, and validator.

**examples/**

Contains sample HTML files used to test both valid and invalid cases.

## 5. How the Program Works

The program follows these steps:

1. The user provides an HTML file path when running the program.
2. The program reads the file using UTF-8 encoding.
3. The tokenizer separates the HTML source into tokens.
4. The validator checks the document structure and HTML rules.
5. When an opening tag is found, its name and line number are pushed onto the Stack.
6. When a closing tag is found, the program checks the top of the Stack.
7. If the closing tag matches the last opened tag, it is removed from the Stack using `pop()`.
8. If the tags do not match, the program reports the error and its line number.
9. At the end, the program checks whether any tags are still open.

## 6. HTML Rules Checked

The program checks the following rules:

- The document must contain one `<!DOCTYPE html>` before the `<html>` root.
- The `<html>` element must contain exactly two direct element children: `<head>` followed by `<body>`.
- The structural tags must be used in their correct positions.
- Ordinary HTML elements must have matching opening and closing tags.
- Tags must close in the correct order.
- Tag names and DOCTYPE are checked without considering uppercase or lowercase letters.
- The void elements `br`, `hr`, `img`, `meta`, `link`, and `input` do not need closing tags.
- Attributes must have single-quoted or double-quoted values.
- HTML comments must have opening and closing comment markers.
- A literal less-than sign in text must be written as `&lt;`.
- The program tracks line numbers to help identify errors.

## 7. How to Run the Program

### Requirements

- Python 3 installed on your computer.
- No additional Python packages are required.

### Step 1: Open the project folder

Open the project folder in VS Code or a terminal.

### Step 2: Run a valid HTML file

```bash
python main.py examples/valid.html
```

Expected output:

```text
Valid HTML under the assignment rules
```

### Step 3: Run an invalid HTML file

```bash
python main.py examples/invalid.html
```

If the file contains an error, the program displays the problem and its line number.

For example:

```text
Line 5: Expected </p>, found </div>
```

## 8. How to Run the Tests

The project includes unit tests for the Stack, tokenizer, and validator.

Run all tests using:

```bash
python -m unittest discover -s test -v
```

The tests check different situations, including:

- Adding and removing items from the Stack.
- Checking the order of stack operations.
- Tokenizing opening and closing tags.
- Handling single and double quotes in attributes.
- Detecting malformed tags and comments.
- Checking valid HTML documents.
- Detecting incorrect tag order and missing elements.
- Checking error line numbers.

## 9. Conclusion

Through this assignment, I practiced implementing a Stack data structure and using it in a practical problem.

I also learned how to read files, process text, separate HTML into tokens, and write unit tests in Python.

The project helped me understand how the Last-In, First-Out (LIFO) principle of a Stack can be used to check whether HTML tags are properly nested and closed.