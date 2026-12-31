def vyxal(s):
 assert s.isascii() and s.endswith('\n')
 q=chr(96)
 return q+s[:-1].replace('\\','\\\\').replace(q,'\\'+q).replace('\r','\\r')+q
wrap={'vyxal':vyxal}
labels={'vyxal':['Vyxal','Local Scheme / BiwaScheme']}
def register(reg):
 reg('vyxal','qjs',['--std','--script','/tools/schemefourteen/vyxal.js'],[
 ('6 7*','42\n'),('0[1|6:+]','12\n'),('3(n,)','1\n2\n3\n'),
 ('1[2[9|8]|7]','9\n'),('6 7!','2\n')],
 'github.com/Vyxal/Vyxal')
