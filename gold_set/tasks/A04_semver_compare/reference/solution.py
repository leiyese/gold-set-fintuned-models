def _parse(v: str):
    v = v.split("+", 1)[0]
    if "-" in v:
        core, pre = v.split("-", 1)
        pre_parts = pre.split(".")
    else:
        core = v
        pre_parts = []
    major, minor, patch = [int(x) for x in core.split(".")]
    return (major, minor, patch), pre_parts

def _cmp_pre(a_parts, b_parts):
    if not a_parts and not b_parts:
        return 0
    if not a_parts:
        return 1
    if not b_parts:
        return -1
    for a, b in zip(a_parts, b_parts):
        a_is_num = a.isdigit()
        b_is_num = b.isdigit()
        if a_is_num and b_is_num:
            ai, bi = int(a), int(b)
            if ai < bi:
                return -1
            if ai > bi:
                return 1
        elif a_is_num and not b_is_num:
            return -1
        elif not a_is_num and b_is_num:
            return 1
        else:
            if a < b:
                return -1
            if a > b:
                return 1
    if len(a_parts) < len(b_parts):
        return -1
    if len(a_parts) > len(b_parts):
        return 1
    return 0

def semver_compare(a: str, b: str) -> int:
    a_core, a_pre = _parse(a)
    b_core, b_pre = _parse(b)
    if a_core < b_core:
        return -1
    if a_core > b_core:
        return 1
    return _cmp_pre(a_pre, b_pre)
