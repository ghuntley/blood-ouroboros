import json
def rillfujo(s):
    assert s.endswith('\n')
    text=s[:-1]
    pairs=[]
    for n in (1024,128,16,4):
        key='~rB'+str(n)+'~'
        assert key not in text
        run=chr(92)*n
        if run in text:
            text=text.replace(run,key)
            pairs.append((key,n))
    expr=json.dumps(text,ensure_ascii=False)
    for key,n in pairs:
        expr=f'replace({expr},{json.dumps(key)},repeat({json.dumps(chr(92))},{n}))'
        text=text.replace(key,chr(92)*n)
    assert text==s[:-1]
    return 'print('+expr+')\n'
wrap={'rillfujo':rillfujo}
labels={'rillfujo':['Rill (Fujo930)','Fujo930/rill-lang']}
def register(reg):
 reg('rillfujo','python',['-B','/tools/goteampyqth/rillfujo.py'],[('let twice = fn(x) { x * 2 }\n21 |> twice |> print','42\n'),('print(match 2 { 0 -> "zero", _ -> "many" })','many\n'),(rillfujo('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Fujo930/rill-lang')
