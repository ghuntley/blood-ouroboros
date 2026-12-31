import json
def frame(s):
    return 'ORIGO IMPERII\n'+s+'\nRVINA IMPERII\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return frame('IMPRIME('+json.dumps(s[:-1])+')')
wrap={'roman':encode}
labels={'roman':['Roman','Classical numerals, control flow and variables / CPython WASI']}
controls=[
(frame('VARIABILIS_CONSTANS x = XLIX\nIMPRIME(x - VII)'),'42\n'),
(frame('PONE_VARIABILEM n = III\nDVM (n > I) { IMPRIME(n) n = n - I }'),'3\n2\n'),
(frame('SI (IV === V) { IMPRIME("bad") } ALITER { IMPRIME("good") }'),'good\n'),
(encode('test "hi"\\\nx\n'),'test "hi"\\\nx\n')]
negative=frame('IMPRIME(IIII)')
def register(reg):
    reg('roman','python',['-B','/tools/pulse60a/roman.py'],controls,'esolangs.org/wiki/Roman')
