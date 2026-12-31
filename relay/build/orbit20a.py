import re
def functionality(s):
    assert '\r' not in s
    parts=['string fromcode quote 34','string fromcode lf 10']
    for t in re.split(r'(["\n])',s):
        if t:
            parts.append('output '+({'\n':'lf','"':'quote'}.get(t,'"'+t+'"')))
    return '\n'.join(parts)+'\n'
wrap={'functionality':functionality}
labels={'functionality':['Functionality','Dominicentek scalar and string VM / CPython WASI']}
def register(reg):
 reg('functionality','python',['-B','/tools/orbit20a/functionality.py'],[
 ('var n 3\nwhile n > 0 [\noutput n\nvar n n-1\n]','321'),
 ('string substring s "work" 1 3\nstring combine t s "bit"\noutput t','orbit'),
 ('function f [\noutput 6*7\n]\nloop 2 [\ncall f\n]','4242'),
 ('var n 9223372036854775807+1\nif n < 0 [\noutput 1\n]\nelse [\noutput 2\n]','1'),
 (functionality('X "ab"\nY'),'X "ab"\nY')
 ],'esolangs.org/w/index.php?title=Functionality&oldid=87533')
