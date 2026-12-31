import json
def quote(s):
    assert s.endswith('\n')
    return json.dumps(s[:-1],ensure_ascii=False)
def circa(s):return 'text = '+quote(s)+'\nprint(text)\n'
def answerset(s):return 'ready.\nemit :- ready, not blocked.\n#show.\n#show '+quote(s)+' : emit.\n'
def myghty(s):
    assert s.endswith('\n')
    raw="'"*3
    out=[]
    for line in s[:-1].split('\n'):
        if raw not in line and not line.endswith(("'","\\")):
            value='r'+raw+line+raw
        else:
            value=json.dumps(line,ensure_ascii=False)
        out.append('% body = '+value+'\n<% body %>\n')
    return ''.join(out)
wrap={'myghty':myghty,'answerset':answerset,'circa':circa}
labels={'myghty':['Myghty','Local substitutions and control lines / CPython WASI'],'answerset':['Answer Set Programming','Local propositional normal stable-model solver / CPython WASI'],'circa':['circa','Local Circa list and iteration subset / CPython WASI']}
def register(reg):
    reg('myghty','python',['-B','/tools/comet45a/myghty.py'],[
        ('% for x in range(1,4):\n<% x * x %>\n% # end for\n','1\n4\n9\n'),
        ('% names = ["A","B"]\nCount: <% len(names) %>','Count: 2'),
        ('% if 1:\n<% 6 * 7 %>!\n% # end if\n','42!\n')],'pythonhosted.org/Myghty/documentation.html')
    reg('answerset','python',['-B','/tools/comet45a/asp.py'],[
        ('a :- not b.\nb :- not a.\n','b\na\n'),
        ('a :- not b.\nb :- not a.\n:- b.\nc :- a.\n','a c\n'),
        ('a :- not a.\n','UNSATISFIABLE\n'),
        ('go.\n#show.\n#show "yes" : go.\n#show "no" : not go.\n','yes\n')],'potassco.org/guide/language/')
    reg('circa','python',['-B','/tools/comet45a/circa.py'],[
        ('for i in [1 2 3]\n  print("n=" i*i)\n','n=1\nn=4\nn=9\n'),
        ('xs = [4 7]\n@xs.append(6)\nprint(xs[1] * xs[2])\n','42\n'),
        ('xs = []\nfor i in [3 8]\n  @xs.append(i)\nprint(xs.length)\n','2\n')],'github.com/andyfischer/circa/tree/39d6473b44bb1f7598703d3f6aed3b4c9942aa27')
