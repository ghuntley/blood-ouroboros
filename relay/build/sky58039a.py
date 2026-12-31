# SPDX-License-Identifier: 0BSD
import pyqt2416h
D='__INSERT_TABLE__'
AB='0123456789abcdefX'
def bits(n):return ''.join('o ' if n>>i&1 else 'z ' for i in range(8))
prefix='a.b.c.z.o.'
def table(d):return d.translate({ord(c):bits(ord(c)) for c in set(d)})
class Program(str):pass
def emit(t):
 x=t.encode().decode('latin1')
 r=Program(prefix+D.join(table(y) for y in x.split(D))+'a\n')
 r.src=x
 return r
def tfi(t):
 text=t.src
 base=pyqt2416h.tfilang(text+'\n').split('\n')[0]
 mapping='{'+','.join(str(i)+":'"+bits(i)+"'" for i in range(256))+'}'
 return base+"\npaadu_gajaala('"+prefix+"'+data.translate("+mapping+")+'a')\n"
hosts={'tfilang':tfi}
wrap={'refsky39':emit}
labels={'refsky39':['Referencement','Pure lambda calculus subset with native bit output / C WASI']}
cases={'refsky39':[(prefix+'o z z z z z o z a','A'),(prefix+'(x.x) z o z z z z o z a','B'),('aa.bb.cc.zz.oo.(k.v.k) oo zz oo zz zz zz zz oo zz aa','C')]}
negative={'refsky39':prefix+'z q'}
def register(reg):
 reg('refsky39','sky58039a',['refsky39'],cases['refsky39'],'esolangs.org/w/index.php?title=Referencement&oldid=82053')
