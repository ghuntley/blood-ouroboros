def fthue(s):
 t=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\.').replace('\r','\\:')
 return 'A()=drop("!'+t+'")\ndrop(!x)=x\n'
wrap={'fthue':fthue}
labels={'fthue':['FThue','Local Scheme / BiwaScheme']}
def register(reg):
 reg('fthue','qjs',['--std','--script','/tools/schemeeighteen/fthue.js'],[
 ('A()=rev("abc")\nrev()=\nrev(x rest)=rev(rest) x\n','cba'),
 ('A()=pair(12,12)pair(12,3)\npair(x,x)="yes"\npair(x,y)="no"\n','yesno'),
 ('A()=split(1012)\nsplit(x0y)=y x\n','121'),
 ('A()=prefix("abcd")\nprefix(x"cd")=x\n','ab')],
 'github.com/luiscresporuiz/esoteric')
