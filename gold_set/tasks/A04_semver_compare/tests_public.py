from solution import semver_compare

assert semver_compare("1.0.0", "1.0.0-alpha") == 1
assert semver_compare("1.2.3", "1.10.0") == -1
assert semver_compare("2.0.0", "2.0.0") == 0
