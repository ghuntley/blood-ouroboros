import sun56019b as base
D=base.D
group=22
def bits(d):return d.translate({ord(c):format(ord(c),'08b') for c in set(d)})
def norsdata(d):return bits(d).translate({48:'0\n',49:'1\n'})
def cldata(d):return bits(d).translate({48:'0#',49:'1#'}).replace('#','P')
def nors(t):
 assert t.isascii()
 p=base.Src('1\n'+D.join(norsdata(x) for x in t.split(D)));p.raw=t;return p
def cl(t):
 p=base.Src(t.replace('\n','P')+'\n');p.raw=t.raw;return p
def swarna(t):
 body,ops=base.pack(t.raw,bits)
 return 'let src = "'+body+'"; '+''.join('src = replace(src,"'+k+'","'+v+'"); ' for k,v in ops)+'src = replace(src,"0","0P"); src = replace(src,"1","1P"); print("1P" + src)\n'
wrap={'cl58024':cl}
hosts={'swarna':swarna,'nors19':nors}
table={'cl58024':cldata,'nors19':norsdata}
labels={'cl58024':['Codelen','Checked integer accumulator with program length and squaring / C WASI']}
tests={'cl58024':[('3p2p1p','3\n2\n1\n'),('l+*P','64\n'),('5+*p-p','100\n0\n')]}
bad={'cl58024':'p'}
refs={'cl58024':'esolangs.org/w/index.php?title=Codelen&oldid=162383'}
def register(reg):
 for k,v in tests.items():reg(k,'sky58024a',[k],v,refs[k])
