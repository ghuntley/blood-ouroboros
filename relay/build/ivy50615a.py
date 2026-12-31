import json
def fj(s):
    lines=['startup']
    for i,t in enumerate(s.split(')')):
        if i:lines.append('output_char 41')
        if t:lines.append('output '+json.dumps(t,ensure_ascii=False))
    return '\n'.join(lines+['loop',''])
def fb(s):
    assert ')' not in s and s.endswith('\n')
    lines=s[:-1].split('\n')
    return 'range(1,'+str(len(lines))+')\n'+'\n'.join('when('+str(i)+')'+t for i,t in enumerate(lines,1))+'\nFi1Bu1\n'
def mathc(s):
    assert s.endswith('\n')
    return ''.join('disp('+json.dumps(t,ensure_ascii=False)+');\n' for t in s[:-1].split('\n'))
def gt(s):
    return '-0 '+json.dumps(s,ensure_ascii=False)
def tolk(s):
    return 'get fun message(): string { return '+json.dumps(s,ensure_ascii=False)+'; }'
def step(old,new,s):
    # A B A C B D C old D new D s
    return '~a~bacb'+old+'c'+new+'c'+s
def sw(s):
    # The successor's first character is synthesized through a rewrite.
    assert s and s[0]!='@'
    mark='!switch!'
    while mark in s:mark+='!'
    return '~a~ba@b'+mark+'@'+s[0]+'@'+mark+s[1:]
wrap={'flipjump':fj,'fixxbuxx':fb,'mathcortex':mathc,'gtf':gt,'tolk':tolk,'safeword':sw}
records={
'flipjump':('FlipJump','STL macros, bit output and repetition','esolangs.org/w/index.php?title=FlipJump&oldid=197830',[
('startup\nrep(3, i) output_char 65+i\nloop','ABC'),('startup\noutput_char 6*11\nloop','B'),('startup\noutput "a"\noutput_char 66\nloop','aB')]),
'fixxbuxx':('FixxBuxx','Counter rules and finite ranges','esolangs.org/w/index.php?title=FixxBuxx&oldid=115791',[
('range(1,4)\nFi2Bu3','1\nFizz\nBuzz\nFizz\n'),('range(5,6)\nFi2Bu3\nFizzBuzz -> six','5\nsix\n'),('range(1,3)\nwhen(2)two\nFi2Bu3','1\ntwo\nBuzz\n')]),
'mathcortex':('MathCortex','Scalar evaluator and disp','mathcortex.com/doc/doc.html',[
('a = 3; b = 14; disp(a*b);','42\n'),('x=2; x+=7; disp(x);','9\n'),('print(6-1);','5\n')]),
'gtf':('GTF','Visit counters and computed line jumps','esolangs.org/w/index.php?title=GTF&oldid=175660',[
('n "A"\n0 "B"','AAB'),('3*n "x"\n0 "y"\n4 "z"','xz'),('n+1 "m"\n1 "n"','mnm')]),
'tolk':('Tolk','Typed getter, local values and arithmetic','github.com/ton-blockchain/ton/tree/0488cdb7cd63d23a7b06df1d0ff009195c5f335d/tolk',[
('get fun answer(): int { val n = 6; return n * 7; }','42'),('get fun result(): int { var x = 4; x = x + 8; return x; }','12'),('get fun say(): string { val text = "test"; return text; }','test')]),
'safeword':('Safeword','Delimiter discovery and iterative substitution','esolangs.org/w/index.php?title=Safeword&oldid=189169',[
(step('x','Y','x0x'),'Y0Y'),(step('oo','ea','moon'),'mean'),(step('ab','_','abzab'),'_z_')])}
labels={k:[n,d+' / CPython WASI'] for k,(n,d,r,t) in records.items()}
def register(reg):
    for k,(n,d,r,t) in records.items():reg(k,'python',['-B','/tools/ivy50615a.py',k],t,r)
