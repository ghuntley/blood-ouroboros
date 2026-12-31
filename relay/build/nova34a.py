def encode(s):
    assert not any(ord(c)<32 and c not in '\n\t\r' for c in s)
    text=s.replace('\\','\\\\').replace('"','\\"').replace('\n',r'\n').replace('\t',r'\t').replace('\r',r'\r')
    return 'make main[print["'+text+'"]]'
wrap={'gsharp':encode}
labels={'gsharp':['G Sharp','Local G# bracketed imperative interpreter / CPython WASI']}
controls=[
 ('assign #n as 4\nmake main[loop n > 1 [print[n] assign n as #n-1] print[n]]','4321'),
 ('make main[assign #x as 7 if x=7 [print[x*6]] else [print[0]]]','42'),
 ('make main[assign $s as "abc" print[s,"-",s,"\\n"]]','abc-abc\n'),
 ('make main[assign x as 0 if x [print[0]] orif x=0 [print[1]] else [print[2]]]','1'),
 (encode('hello [ ] \\ " \n'), 'hello [ ] \\ " \n')]
def register(reg):
 reg('gsharp','python',['-B','/tools/nova34a/run.py'],controls,'esolangs.org/w/index.php?title=G_Sharp&oldid=188205')
