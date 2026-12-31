def sflynlang(s):
    assert s.endswith('\n')
    def literal(line):
        return "'" + line.replace("'", """'+"'"+'""") + "'"
    return ''.join('print('+literal(line)+')\n' for line in s[:-1].split('\n'))
wrap={'sflynlang':sflynlang}
labels={'sflynlang':['Sflynlang','sflynlang/sflynlang-interpreter']}
def register(reg):
    reg('sflynlang','teamrustkl',[],[
        ('func greet(n: string): string { return "Hi " + n; }\nprint(greet("Ada"));','Hi Ada\n'),
        ('if (6 > 1) { print("foo"); }','foo\n'),
        (sflynlang("a'b\nc\n"),"a'b\nc\n")
    ],'github.com/sflynlang/sflynlang-interpreter')
