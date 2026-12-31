"""HadesLang v0.3-alpha, independent interpreter subset."""
def source(s):
    if not s.endswith('\n') or any(x in s for x in ("'",'\r','\\n','\\t','//','\\/','|>')):
        raise ValueError('requires LF-terminated text without apostrophes or conflicting escapes')
    return "out:'"+s[:-1].replace('\n','\\n')+"'\n"
wrap={'hadeslang':source}
labels={'hadeslang':['HadesLang','HadesLang v0.3-alpha subset / CPython WASI']}
ref='github.com/Azer0s/HadesLang/tree/d0ff4550a42e9b1a6f11f7e829015bfe8b4e6a4e'
tests=[("out:'Hello world'\n","Hello world\n"),("a as num = 6\nout:[$a * 7]\n","42\n"),("out:[dtype:12]\n","NUM\n"),("a as word = 'out:b'\nb as word = 'Hades'\n#a\n","Hades\n")]
def register(reg):
    reg('hadeslang','python',['-B','/tools/compacthades.py'],tests,ref)
import json
def protect(encoder):
    def emitter(s):
        suffix='); return 0; }\n'
        substitutions=[]
        prefix='QQQ'
        while prefix in s:prefix+='Q'
        for idx,ch in enumerate('\\`{}"'):
            if s.count(ch)>100:
                key=prefix+str(idx)+'Z'
                s=s.replace(ch,key)
                substitutions.append('.replace('+json.dumps(key)+','+json.dumps(ch)+')')
        body=encoder(s)
        assert body.endswith(suffix)
        return body[:-len(suffix)]+''.join(substitutions)+suffix
    return emitter
