def say(s):
    assert not any(c in s for c in "'\r\n")
    return 'A: "A, it is \''+s+'\'"\nA: "A, it is what you think it is not"\n'
wrap={'saynone1':say}
labels={'saynone1':['Say','None1 dialogue and conditional jump interpreter / CPython WASI']}
tests=[
 ("""A: "A, it is 'Hello, World!'"
A: "A, it is what you think it is not"
""",'Hello, World!'),
 ("""A: "B, it is 'ok'"
A: "Yes, B, it is 4, not 'ok'"
A: "B, it is 'bad'"
A: "B, it is what you think it is not"
""",'ok'),
 ("""A: "No, B, it is 'set', not 'not empty'"
A: "Yes, B, it is what you think it is not, not 'set'"
A: "No, B, it is 1, not 'set'"
""",'set'),
 ("""A: "X, it is 'a'"
B: "X, it is what you think it is not"
A: "Yes, X, it is 'b', not 'a'"
B: "No, X, it is 2, not 'b'"
A: "X, it is what you think it is not"
""",'ab'),
 (say('abc "42"'),'abc "42"')]
def register(reg):
 reg('saynone1','python',['-B','/tools/nova30b/say.py'],tests,'esolangs.org/w/index.php?title=Say&oldid=175415')

def pile(s):
    # The RapidBATCH ancestor requires apostrophes to be emitted indirectly.
    from schemethirtysix import pile as previous
    if "'" not in s:return previous(s)
    header='proc Slash STDOUT 92 chr write end\n'
    return header+' STDOUT 39 chr write '.join(previous(part).removeprefix(header) for part in s.split("'"))
