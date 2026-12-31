begin='start-here: ambee expand-text entire-content standard-output amenn ---- '
def emit(s):
    assert s.endswith('\n') and s[:-1]==' '.join(s[:-1].split())
    assert not set(s.split()).intersection(('----','new-line','no-space','one-space','relay-line','entire-content'))
    return begin+'entire-content: relay-line new-line ---- relay-line: '+s[:-1]+' ----\n'
wrap={'dashrep':emit}
labels={'dashrep':['Dashrep','Original Dashrep phrase expansion subset / CPython WASI']}
def register(reg):
    reg('dashrep','python',['-B','/tools/atlas25f/run.py'],[
        (begin+'entire-content: greeting-name no-space ! ---- greeting-name: Hello first-name ---- first-name: Ana ----','Hello Ana!'),
        (begin+'entire-content: first-row new-line next-row ---- first-row: abc no-space def ---- next-row: first-row first-row ----','abcdef\nabcdef abcdef'),
        (begin+'entire-content: left-side no-space right-side ---- left-side: up ---- right-side: down ----','updown'),
        (emit('Hello World\n'),'Hello World\n')],'github.com/cpsolver/Dashrep-language/tree/ca67f755718cf749d6f595a9800b1b1e0820b1f1')
