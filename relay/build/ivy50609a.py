from json import dumps
import re
def ct(s):return '{'+s+'}^_@\n'
def wo(s):
    assert '\n' not in s and '\r' not in s
    return re.sub(r'[\\{}|`$]',lambda m:chr(92)+m[0],s)
def de(s):
    assert not re.search(r'<\s*\w+\s*>',s)
    return 'Programm sagt '+dumps(s)
def polar(s):return 'result(x) if x = '+dumps(s)+';'
def look(s):
    assert '@{' not in s
    return 'constant: body { value: '+dumps(s)+' } constant: result { value: "@{body}" }'
def kappa(s):
    assert s.endswith('\n')
    return '%mod: [true] do $PRINT ('+dumps(s[:-1]).replace('{',r'\u007b').replace('}',r'\u007d')+');\n'
wrap=dict(ctivy=ct,woivy=wo,deivy=de,polarivy=polar,lookivy=look,kapivy=kappa)
labels={
'ctivy':['Ctonia','Nested code blocks, calls and stack shuffling / Python WASI'],
'woivy':['Writeover','AQS brace alternatives and Cartesian products / Python WASI'],
'deivy':['Deutsch','Lists, arithmetic and interpolation / Python WASI'],
'polarivy':['Polar','Unary rule solver with arithmetic guards / Python WASI'],
'lookivy':['LookML','Manifest constant resolution / Python WASI'],
'kapivy':['Kappa','Initial perturbation and expression evaluator / Python WASI']}
tests={
'ctivy':[('{Hi}^@@','HiHi'),('{x}{y}$@@','xy'),('{{go}@}.','go')],
'woivy':[('A{B|{C|D}E}','AB\nACE\nADE'),('X{y}Z','XyZ\nXZ'),('a{1|2}{b|c}','a1b\na1c\na2b\na2c')],
'deivy':[('A ist 4.\nB addiert A und 8 und merkt sich das Ergebnis.\nB sagt <B>.','12'),('X ist eine Liste aus Zahlen.\nX fügt der Liste 7 hinzu.\nA liest aus X die Stelle 1.\nA äußert: "Z=< A >"','Z=7'),('B berechnet die Differenz zwischen 10 und 4 aus und merkt sich das Ergebnis.\nB sagt <B>.','6')],
'polarivy':[('result(x) if n = 4 and x = n*3+1;','13'),('result(x) if x = 3 and x > 8; result(y) if y = 9;','9'),('result(a) if a = "red"; result(b) if b = "blue";','red\nblue')],
'lookivy':[(look('n'),'n'),('constant: A { value: "xx" } constant: B { value: "@{A}y" } constant: result { value: "@{B}-@{A}" }','xxy-xx'),('constant: first { value: "A" } constant: result { value: "@{first}@{first}" }','AA')],
'kapivy':[("%var: 'a' 7\n%mod: [true] do $PRINT ('a'*6);",'42\n'),('%mod: [E]=0 do $PRINT ("t=" . [T]);','t=0\n'),('%mod: [false] do $PRINT ("no");\n%mod: 2*3>5 do $PRINT ("yes");','yes\n')]}
bad=dict(ctivy='{x',woivy='a{B',deivy='X sagt <Y>.',polarivy='result(x) if x = q;',lookivy='constant: result { value: "@{missing}" }',kapivy='%mod: [true] do $PRINT (2+);')
refs=['esolangs.org/w/index.php?title=Ctonia&oldid=121736','esolangs.org/w/index.php?title=Writeover&oldid=140363','esolangs.org/w/index.php?title=Deutsch&oldid=208173','github.com/osohq/oso/blob/5fefae15ed140f8f85a9d504c765283c7e3822c4/docs/content/any/reference/polar/polar-syntax/index.md','cloud.google.com/looker/docs/reference/param-manifest-constant','github.com/Kappa-Dev/KaSim/blob/9eab3046aa7090f725e37fa75c7388b3dd529ca2/man/KaSim_manual.tex']
def register(reg):
    for k,r in zip(wrap,refs):reg(k,'python',['-B','/tools/ivy50609a/run.py',k],tests[k],r)
