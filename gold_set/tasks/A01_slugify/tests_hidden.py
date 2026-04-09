from solution import slugify

assert slugify("___") == ""
assert slugify("Café au lait") == "caf-au-lait"
assert slugify("----abc----") == "abc"
assert slugify("Version 2.0.1") == "version-2-0-1"
