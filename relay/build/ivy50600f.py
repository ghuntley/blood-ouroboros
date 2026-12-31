D='__INSERT_TABLE__'
def enc(c):return '+'.join(format(ord(c),'07b'))+'------>++++++>------'
def table(s):return s.translate({i:enc(chr(i)) for i in range(128)})
def emit(s):
    assert s.isascii()
    o=Link(D.join(map(table,s.split(D)))+'\n');o.raw=s
    return o
def parent(s):
    a,b=s[:-1].split(D)
    d='"'+D+'"'
    for x,y in [('0','O'),('1','I')]+[(dict(zip('01','OI')).get(c,c),enc(c)) for c in '0123456789abcdefX']:
        d='(replaceAll '+d+' "'+x+'" "'+y+'")'
    return '(print "'+a+'") (print '+d+') (println "'+b+'")\n'
class Link(str):pass
def cajyu(s):
    a,b=s.raw.split(D)
    alpha='0123456789abcdefX'
    chars='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
    mapping=dict(zip(alpha,chars))
    m={c:v for (c,_),v in zip(Counter(a+b).most_common(),list(chars)+['~'+c for c in chars]+[':'+c for c in chars])}
    def lit(x):
        initial="('"+x.translate(str.maketrans(m))+"')"
        return initial+''.join(".split('"+m[c]+"').join('"+enc(c)+"')" for c in reversed(m) if c in x)
    d="'"+D+"'"+''.join(".split('"+k+"').join('"+v+"')" for k,v in mapping.items())+''.join(".split('"+v+"').join('"+enc(k)+"')" for k,v in mapping.items())
    return "const s: String = "+lit(a)+'+'+d+'+'+lit(b)+"; console.log(s);\n"
from collections import Counter
cases=[('1+0+0+1+0+0+0------>++++++>','H'),('0+0+<--[++]-[+]+.-[+]>>','\x01'),('1+1+<--[++]-[+]+.-[+]>>','\x00'),(emit('A!\n'),'A!\n')]
bad=[b'1>',b'<>]']

wrap={'norgraf00':emit}
labels={'norgraf00':['Nor-Graf','Nor-Graf connected node and NOR evaluator / C WASI']}
def register(reg):
    reg('norgraf00','ivy50600f',[],cases,'esolangs.org/wiki/Nor-Graf')
