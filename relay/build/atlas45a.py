def pure(s):
    assert '"' not in s
    return '"'+s+'"!~\n'
def huit(s):
    return "&34>'".join('&"'+piece+'">' for piece in s.split('"'))+'\n'
wrap={'purestack':pure,'huit':huit}
labels={'purestack':['PureStack','PureStack integer, string and named stacks subset / CPython WASI'],
        'huit':['Huit','Huit queue, arithmetic and switch subset / CPython WASI']}
def register(reg):
    tests={'purestack':[('2 3 ^ ` * 1 + !~','65'),('A| "AB" B| "CD" ~, # !~ !~','ABCD'),('6 2 / 1 - !~','2')],
           'huit':[("&60&5+>'","A"),('&"hi"&"!!"+>','hi!!'),('&3&3=[no,yes](no)&"bad">(yes)&"ok">','ok')]}
    for name,fn in wrap.items():
        args=['-B','/tools/atlas45a/run.py',name]
        reg(name,'python',args,tests[name]+[(fn("test\n'\\"),"test\n'\\")],'esolangs.org/wiki/'+labels[name][0])
