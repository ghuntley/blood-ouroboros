def configplus(s):
    assert s.endswith('\n') and len(s.split())==3 and ' '.join(s.split())+'\n'==s
    assert not any(t in s for t in ['"',';','//'])
    return 'sar_function emit echo $1 $2 $3\nemit '+s
wrap={'configplus':configplus}
labels={'configplus':['Config+','SourceAutoRecord offline command subset / CPython WASI']}
def register(reg):
    reg('configplus','python',['-B','/tools/orbit15c/main.py'],[
       ('sar_function show echo "$1"\nshow "hello world"','hello world\n'),
       ('svar_set n 6\nsvar_mul n 7\nsar_function value echo "$n"\nvalue','42\n'),
       ('sar_alias go "echo one;echo two"\nsvar_set ok 1\nconds ?ok=1 "go" "echo nope"','one\ntwo\n'),
       ('svar_set n 8\nsvar_sub n 2\ncond !?n=0&?n=6 "echo pass"','pass\n'),
       (configplus('one two three\n'),'one two three\n')
    ],'esolangs.org/w/index.php?title=Config%2B&oldid=123061')
