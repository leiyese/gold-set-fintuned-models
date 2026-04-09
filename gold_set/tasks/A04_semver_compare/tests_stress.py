from solution import semver_compare

pairs = [
    ("1.0.0-alpha", "1.0.0-alpha.1", -1),
    ("1.0.0-beta", "1.0.0-beta.2", -1),
    ("1.0.0-rc.1", "1.0.0-rc.1", 0),
    ("3.2.1", "3.2.0", 1),
]
for a, b, exp in pairs:
    assert semver_compare(a, b) == exp
