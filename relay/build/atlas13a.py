import json
def eleven(s):
    return 'V text = '+json.dumps(s,ensure_ascii=False)+'\nprint(text, end\' "")\n'
wrap={'elevenl':eleven}
labels={'elevenl':['11l','Independent 11l expression and range loop subset / QuickJS']}
def register(reg):
    reg('elevenl','qjs',['--std','--script','/tools/atlas13a.js'],[
        ('V base = 4 + 2\nprint(base * 7)\n','42\n'),
        ('L(i) 1..3 {print(‘*’ * i)}\n','*\n**\n***\n'),
        ('L 2 {L(x) 0.<3 {print(x, end\' "")}\nprint()}\n','012\n012\n'),
        ('L(c) "abc" {print(c)}\n','a\nb\nc\n'),
        (eleven('Hello "x"\\\nworld!'),'Hello "x"\\\nworld!')],'11l-lang.org/doc/')
