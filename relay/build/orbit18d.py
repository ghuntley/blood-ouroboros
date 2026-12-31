def source(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and not s.startswith('$')
    return 'Output: '+s
labels={'skriptplus':['Skript+','Mihai Popa buffer commands / Python WASI']}
wrap={'skriptplus':source}
def example(name,body):
    return 'CreateBuf: $'+name+'$\n$'+name+'$: {\n'+body+'\n}\nOpenBuf: $'+name+'$\nJoinAllChars: $'+name+'$ => $res$\nOutput: $res$\nCloseBuf: $'+name+'$\n'
def register(reg):
    reg('skriptplus','python',['-B','/tools/orbit18d/main.py'],[
       (example('Hello','[H]\n[i]\n[33]'),'Hi!\n'),
       (example('abc','[65]\n[32] @ Space\n[B]'),'A B\n'),
       (example('first','[52]\n[50]')+example('second','[x]'),'42\nx\n'),
       (source('Hello, world!\n'),'Hello, world!\n')
    ],'esolangs.org/w/index.php?title=Skript%2B&oldid=152747')
