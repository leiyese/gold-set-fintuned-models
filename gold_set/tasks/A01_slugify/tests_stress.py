from solution import slugify

inputs = [
    "x",
    "___a___b___",
    "A__B__C__D",
    "你好 hello *** world 123",
    "-----",
]
for text in inputs:
    out = slugify(text)
    assert "--" not in out
    assert out == out.strip("-")
    for ch in out:
        assert ch == "-" or ch.isdigit() or ("a" <= ch <= "z")
