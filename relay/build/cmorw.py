def lira(s):
    assert s.endswith('\n') and '\r' not in s and '\0' not in s
    data = s[:-1]
    marker = '~Q7!'
    assert marker not in data
    body = data.replace('"', marker)
    eq = '===='
    while (body + ']' + eq + ']').find(']' + eq + ']') != len(body):
        eq += '='
    return ('local raw = [' + eq + '[\n' + body + ']' + eq + ']\n'
            + "local text = string.replace(raw, '" + marker + "', '\\x22')\nprint(text)\n")
def fsnail(s):
 assert '"' not in s
 return 'print "'+s+'"\n'
wrap={'lira':lira,'fsnail':fsnail}
labels={'lira':['Lira','playavillain/liralang'],'fsnail':['FSnail','wild-pointer27/fsnail']}
def register(reg):
 reg('lira','cmorwlira',[],[('local x=5;x+=3;print(x)\n','8\n'),('print(6*7)\n','42\n'),(lira('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/playavillain/liralang')
 reg('fsnail','cmorwfsnail',[],[('push 5 dup sum outint\n','10'),('push 6 push 7 mult outint\n','42'),(fsnail("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/wild-pointer27/fsnail')
