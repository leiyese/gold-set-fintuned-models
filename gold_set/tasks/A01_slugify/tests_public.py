from solution import slugify

assert slugify("Hello, World!") == "hello-world"
assert slugify("  multiple---separators___here ") == "multiple-separators-here"
assert slugify("A B C") == "a-b-c"
