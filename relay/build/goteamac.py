from json import dumps
from goteaml import line
from goteamw import single,raw
def q(s):return dumps(s,ensure_ascii=False)
def us(s):return "'"+dumps(s)[1:-1].replace('\\"','\\u0022').replace("'","\\u0027")+"'"
def buildscript(s):
 s=line(s)
 assert s.startswith('"') and s.endswith('"')
 return 'message('+q(s[1:-1])+')\n'
def kusmala(s):
 assert s.endswith(' \n') and s.isascii()
 return 'cetak('+raw(s[:-2]+'\n')+');\n'
def neu(x):return 'PROG: relay\n    KI: '+x+'\n:PROG\n'
wrap={
 'ymir':lambda s:'module main\nfunc main(){print('+q(line(s))+')}\n',
 'taulang':lambda s:'print('+raw(s)+');\n',
 'kusmala':kusmala,
 'buildscript':buildscript,
 'neu':lambda s:neu(raw(s)),
 'rhue':lambda s:'local x = '+single(s)+'; return x\n',
}
rows=[
 ('ymir','Ymir','bjornaer/ymir',('module main\nfunc main(){print(6*7)}\n','42\n')),
 ('arkana','Arkana','lxstvayne/arkana',('print(6*7)','42\n')),
 ('taulang','TauLang','ishaan1091/TauLang',('sun_liyo_tau a ne_bana_diye 6; print(a*7);','42\n')),
 ('kusmala','Kusmala','Vricap/kusmala',('cetak(6*7);','42 \n')),
 ('buildscript','buildscript','dcdncp/buildscript',('message(20+22)','42\n')),
 ('neu','Neu','Khaktos/neu',(neu('6*7'),'42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t={'kusmala':'abc \n','buildscript':'"abc"\n'}.get(n,'abc\n')
  reg(n,'goteamac'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
def bare(s):
 terms=[]
 for i,k in enumerate((65536,16384,4096,1024,256,64,16,4,1)):
  key='~P'+str(i)
  assert key not in s
  if chr(92)*k in s or terms:
   s=s.replace(chr(92)*k,key)
   terms.append((key,4*('~P'+str(i+1)) if k>1 else chr(92)))
 x=us(s).replace('\\n','\\u000a').replace('\\t','\\u0009')
 for a,b in terms:x='stringReplace('+x+','+us(a)+','+us(b)+')'
 return 'return '+x+' \n'
def arkana(s):
 assert not any(k in s for k in ['\\n','\\t'])
 return 'print("'+line(s).replace('"','\\"')+'")\n'
wrap['bare']=bare
wrap['arkana']=arkana
wrap['lispy']=lambda s:'(std.out.puts '+single(s)+')\n'
