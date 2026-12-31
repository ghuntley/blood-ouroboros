from json import dumps
def freshcc(s):
    assert s.endswith('\n')
    return 'println(' + dumps(s[:-1],ensure_ascii=False) + ');\n'
def fusionad(s):
    assert s.endswith('\n')
    return 'print(' + dumps(s[:-1],ensure_ascii=False) + ')\n'
wrap={'freshcc':freshcc, 'fusionad':fusionad}
labels={'freshcc':['Fresh','CodeClosed/fresh-lang'], 'fusionad':['Fusion','xdityagr/Fusion']}
files={'freshcc':'freshrun','fusionad':'fusionrun'}
samples={
'freshcc':[('let n = 7; println(n * 6);','42\n'),('fn hi(s: string) -> string { return "hi " + s; } println(hi("Ada"));','hi Ada\n')],
'fusionad':[('let n = 6\nprint(n * 7)','42\n'),('let x = if 2 < 3 { 10 } else { 15 }\nprint(x)','10\n')]}
def register(reg):
    for id,(label,repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh24/'+files[id]+'.py'],samples[id],'github.com/'+repo)
