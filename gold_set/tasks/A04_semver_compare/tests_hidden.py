from solution import semver_compare

assert semver_compare("1.0.0-alpha.1", "1.0.0-alpha.beta") == -1
assert semver_compare("1.0.0-alpha.2", "1.0.0-alpha.10") == -1
assert semver_compare("1.0.0+build.1", "1.0.0+build.2") == 0
assert semver_compare("1.0.0-rc.1", "1.0.0") == -1
