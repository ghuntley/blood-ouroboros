def emit(s):
    assert '"' not in s and '\n' not in s
    return 'pout "'+s+'"'
wrap={'strtran':emit}
labels={'strtran':['STRTRAN','STRTRAN string and conditional subset / CPython WASI']}
controls=[('pout replace "h" in "hi" with "b"','bi'),('comp "a" ++ "b" -> "ab" true pout "yes" etrue false pout "no" efalse ecomp','yes'),('comp "x" -> "y" true pout "no" etrue false pout "a" ++ "b" efalse ecomp','ab')]
def register(reg):
    reg('strtran','python',['-B','/tools/comet44c/main.py'],controls,'esolangs.org/wiki/STRTRAN')
