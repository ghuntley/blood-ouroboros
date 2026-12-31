import json
def apol(s):
    assert s.endswith('\n')
    return 'p('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'apol':apol}
labels={'apol':['APOL','APOL cells and expression interpreter / CPython WASI']}
def register(reg):
 reg('apol','python',['-B','/tools/spire48612e/main.py'],[
 ('p(+(1 2))','3\n'),
 ('v(1 2);f(3 v(1 *(¹ 2)));p(¹)','16\n'),
 ('f(3 p(∈));?(=(1 1) p("ok") p("no"))','0\n1\n2\nok\n')
 ],'esolangs.org/w/index.php?oldid=191776')

# Preserve the Peepee poopoo variable code encoding at both added stages.
def gzlang(s):
    import cometP1,re
    assert s.endswith('\n')
    pre,post=s[:-1].split('__INSERT_TABLE__')
    def lit(t):
        return ' + '.join('String.fromCharCode(%d)'%ord(c) if c in '"\\' else json.dumps(c) for c in re.findall(r'[^"\\]+|["\\]',t))
    chain=''.join('.replaceAll("'+c+'","'+v+' ")' for c,v in cometP1.names.items())
    return 'lockedIn msg = "__INSERT_TABLE__"'+chain+'\nspill('+lit(pre)+' + msg + '+lit(post)+')\n'
wrap['gzlang']=gzlang
