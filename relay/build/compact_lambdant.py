def lambdant(s):
    """Restore escaped characters with nested Lambdant replaceAll calls."""
    ops = []
    for kind, char in zip('lmnopq', "'\\\n\r\t\""):
        if char not in s:
            continue
        mark = '~' + kind
        while mark in s:
            mark += kind
        s = s.replace(char,mark)
        ops.append(".replaceAll ('"+mark+"', String.fromCharCode "+str(ord(char))+")")
    expr = "'" + s + "'"
    for op in ops:
        expr = "(" + expr + op + ")"
    return "@emit = [x: x]; &emit " + expr + "\n"
