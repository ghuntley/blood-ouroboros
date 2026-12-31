def program(s):
    return 'Program Relay Emit [ '+s+' ]\n'
def emit(s):
    assert '\\' not in s
    body='declare q char; let q = 34; ' if '"' in s else ''
    return program(body+' print q; '.join('print "'+piece.replace('\n','\\n')+'";' for piece in s.split('"'))).strip()
wrap={'enrtopy':emit}
labels={'enrtopy':['Enrtopy','Enrtopy scalar and control flow subset / CPython WASI']}
controls=[(program('declare count real; let count = 3; while count > 0 [ if count < 3 [ print ":"; ] print count; let count = count - 1; ]'),'3:2:1'),(program('declare letter char; let letter = 60 + 5; print letter;'),'A'),(emit('One "two"\n'),'One "two"\n')]
def register(reg):
    reg('enrtopy','python',['-B','/tools/pulse44a/main.py'],controls,'esolangs.org/wiki/Enrtopy')
