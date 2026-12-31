import re
def dd49(s):
    return '<!{'+ '__INSERT_TABLE__'.join(re.sub(r'[{}\\"\n]',lambda m:'\\%02X'%ord(m[0]),v) for v in s.split('__INSERT_TABLE__'))+'};\n'
def suzy49(s):
    return '16777216,1,1\n!"'+re.sub(r'[\`\\"\n]',lambda m:'\\a%02X'%ord(m[0]),s)+'"@\n'
def esterel49(s):
    assert '\n' not in s
    return 'module Send: output Text(string); emit Text("'+s.replace('"','""')+'") end module'
def olympus49(s):
    assert '"' not in s and '\\' not in s
    return 'Come! Hear my prayer!\nHermes, messenger of Olympus, son of Zeus, please print "'+s.replace('\n',r'\n')+'".'
def fish49(s):
    pos=0
    out=['/']
    for part in re.findall(r'[^)"\n\\{};]+|[)"\n\\{};]',s):
        if len(part)>64 or '__INSERT_TABLE__' in part:
            out.append('('+part+')*')
            continue
        for c in part:
            value=ord(c)
            diff='i'*(value-pos)+'d'*(pos-value)
            reset='i'*(256-pos)+'i'*value
            out.append(min(diff,reset,key=len)+'a')
            pos=value
    return ''.join(out)+'@\n'
def plurple49(s):
    assert '"' not in s and not re.search(r'\[(Start|Minus|Dot|End|LF|Space|hTab|vTab)\]',s)
    return 'say:"'+s.replace('\n','[LF]')+'".'
wrap={f.__name__:f for f in (dd49,suzy49,esterel49,olympus49,fish49,plurple49)}
def olymp(expr):
    return olympus49('')[:-3]+expr+'.'
def est(body):
    return 'module Calc: output Count(integer); '+body+' end module'
def suz(body):return '256,1,1\n'+body+'@'
data={
'dd49':('Dd/dd','Byte variables, hex addressing, block slices and conversions','esolangs.org/w/index.php?title=Dd/dd&oldid=32090',[
    ("<!ABCDEFGH <2 '1 |2;",'CDEF'),('<!{hello world} >$msg; <$msg ^2;','ehll oowlrd'),('<!ab ^8;',r'\61\62'),(dd49('a\nb'),'a\nb')],'<!{oops;'),
'suzy49':('Suzy','One-row playfield, arithmetic, tests and variables','github.com/gvx/suzy/tree/7064ed6659205f865197d01bdb410be1b4326e30',[
    (suz(':a6:b(a*7)!b'),'42'),(suz(':A"Go".A33!A'),'Go!'),(suz(':a4:a(a+2*3)=a10$#@!a'),'10'),(suzy49('Hi!'),'Hi!')],suz('!q')),
'esterel49':('Esterel','Single-instant sequential valued signals and presence tests','www.cs.columbia.edu/~sedwards/classes/2007/w4115-spring/antlr.9up.pdf',[
    (est('signal V(integer) in emit V(6); emit Count(?V*7) end signal'),'42'),
    (est('signal A in present A then emit Count(1) else emit Count(2) end present end signal'),'2'),
    (est('signal B in emit B; present B then emit Count(2+3*5) else nothing end present end signal'),'17'),
    (esterel49('a"b'),'a"b')],est('emit Count("oops")')),
'olympus49':('Olympus','Hermes invocations with adoration and arithmetic','github.com/rottytooth/Olympus/tree/63bd67a89fa9dcc4a0f61fa96e28239b4b322e97',[
    (olymp('six times seven'),'42'),(olymp('nine minus four times two'),'1'),(olymp('"x", "y", and "z"'),'xyz'),(olympus49('a\nb'),'a\nb')],olymp('one').replace('son of Zeus, ','')),
'fish49':('2dFish','Spatial control, accumulator and string register','esolangs.org/w/index.php?title=2dFish&oldid=189785',[
    ('/iisv\n    /isv\n   @oii\\','27'),('/iiiso@','9'),('/(Hi)*iiiiisiiiiiiiia@','Hi!'),(fish49('x)"\n'),'x)"\n')],'/i?@'),
'plurple49':('Plurple','Role-playing stat declarations, calculations, increments and metatext','esolangs.org/w/index.php?title=Plurple&oldid=200007',[
    ('create:ranged-number-x.x:is-6.x:up-2.say:x.','8'),
    ('create melee number y. y is 6 * 7. say y.','42'),
    ('create:ranged-number-a.a:is-12.a:down!say:a.','11'),(plurple49('abc\n'),'abc\n')],'say:undeclared.')}
labels={k:[t[0],t[1]+' / CPython WASI'] for k,t in data.items()}
def register(reg):
    for k,(name,desc,ref,tests,bad) in data.items():
        reg(k,'python',['-B','/tools/arc49749a/'+k+'.py'],tests,ref)
