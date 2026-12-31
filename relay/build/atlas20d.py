import json
def main(body):
    return 'function main(){'+body+'}\n'
def encode(s):
    assert s.endswith('\n') and '\r' not in s
    return main('string text='+json.dumps(s[:-1],ensure_ascii=False)+';say(text);')
wrap={'winxed':encode}
labels={'winxed':['winxed','Winxed typed scalar and string interpreter / CPython WASI']}
def register(reg):
    reg('winxed','python',['-B','/tools/atlas20d/winxed.py'],[
       (main('int a=69;int b=42;int c;c=a+b*2;say(c);say(2*(b+a));'),'153\n222\n'),
       (main('const string sc1="4";int i3=sc1+"2";say(i3);'),'42\n'),
       (main(r'''say(length('hello\n'));say(length("hello\n"));'''),'7\n6\n'),
       (main('string r="ñÑáéíóú";say(length(r));say(bytelength(r));'),'7\n14\n'),
       (main('say(substr("Winxed",-3));say(indexof("abcde","c",3));'),'xed\n-1\n'),
       (encode('hello "world"\\\n'),'hello "world"\\\n')
    ],'github.com/NotFound/winxed/tree/bc97b8e239f862585f1c226266e3ebf5985241ea')
