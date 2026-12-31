import collections,string
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def literal(n):
 s='NEW\n'
 for d in bin(n)[2:]:
    if len(s)>4:s+='CLN\nADD\n'
    if d=='1':s+='INC\n'
 return s
prefix=literal(99)+'PAS\n'+literal(52)
def cmds(n):
 opts=[literal(n)]
 for base,stem in [(99,'PSB\nCLN\nPAS\n'),(52,'CLN\n'),(0,'NEW\n')]:
    for i in range(4):
        d=(n-base+128)%256-128
        opts.append(stem+('INC\n' if d>0 else 'DEC\n')*abs(d))
        stem+='CLN\nADD\n';base*=2
 return min(opts,key=len)+'OUA\n'
ops={i:cmds(i) for i in range(256)}
def table(d,k):return d.translate(ops)
def source(s):
 s=s.encode().decode("latin1")
 v=Program(prefix+D.join(table(t,None) for t in s.split(D))+'END\n');v.raw=s
 return v
def sable(p):
 freq=collections.Counter(p.raw.replace(D,''))
 for c in abc:freq[c]+=300000
 free=[x for x in string.ascii_letters+'!~@#%,:;|<=>?()-' if x not in 'q'+abc+''.join(ops.values())]
 available=iter(free+['q'+a+b for a in free for b in free])
 codes={c:c if c in abc else next(available) for c,_ in freq.most_common()}
 def q(x):return "'"+x.replace('\n',r'\n')+"'"
 expr=q(D.join(t.translate(str.maketrans(codes)) for t in p.raw.split(D)))
 for c in sorted(freq,key=lambda c:(-len(codes[c]),freq[c],c)):
    expr+='.replace('+q(codes[c])+','+q(ops[ord(c)])+')'
 return 'print('+q(prefix)+'+'+expr+"+'END')\n"
wrap=dict(stackup45=source)
hosts=dict(sable=sable)
labels={'stackup45':['Stack Up','Main and auxiliary unsigned byte stacks, arithmetic, loops, integer and ASCII output / WASI SDK 35']}
refs={'stackup45':'esolangs.org/w/index.php?oldid=54367'}
bad={'stackup45':'LOP\nEND'}
def register(reg):
 reg('stackup45','sky58045a',['stackup45'],[
 ('INC\nCLN\nADD\nCLN\nADD\nOUI\nEND','4'),
 ('INC\nINC\nLOP\nCLN\nOUI\nDEC\nSTP\nEND','21'),
 ('DEC\nPAS\nINC\nPSB\nSWP\nOUI\nOUI\nEND','1255'),
 (source('Wow!'),'Wow!')],refs['stackup45'])
