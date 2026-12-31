import re
def microscript(s):
 assert s.isascii()
 special={'"':'z34s','$':'z36s','\n':'z10s','\r':'z13s'}
 return ''.join(special[p] if p in special else '"'+p+'"' for p in re.split('(["$\r\n])',s) if p)+'fah'
wrap={'microscript':microscript}
labels={'microscript':['Microscript','Scheme dual stack interpreter']}
def register(reg):
 reg('microscript','qjs',['--std','--script','/tools/schemeforty/microscript.js'],[
 ('6sz7*','42\n'),
 ('3c65Pz]h','AAA'),
 ('"ab"Cxfah','ab'),
 ('3{pd1}h','3\n2\n1\n'),
 ('"ab"qh','"ba"'),
 (microscript('hi"$\n'),'hi"$\n')],
 'github.com/SuperJedi224/Microscript')
