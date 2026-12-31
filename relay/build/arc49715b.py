import json
def emit(s):
    return 'print('+json.dumps(s,ensure_ascii=False)+');\n'
labels={'diesel':['Diesel','Top-level statements / CPython WASI']}
wrap={'diesel':emit}
checks=[('let x := 6; print(x * 7);','42'),
        ('let var a := 9; a := a - 4; print(a);','5'),
        ('let text := "hello"; print(text); print("\\n");','hello\n')]
def register(reg):
    reg('diesel','python',['-B','/tools/arc49715b.py'],checks,'projectsweb.cs.washington.edu/research/projects/cecil/www/Release/doc-diesel-lang/diesel-spec.ps')
