from json import dumps
from goteaml import line
from goteamw import raw
def prolog(s):
 return ":- initialization(write('"+s.replace('\\','\\\\').replace("'","''").replace('"','\\x22\\')+"')).\n"
def k(s):
 marker='__INSERT_TABLE__'
 if marker not in s:return '0x'+s.encode().hex()+'\n'
 a,b=s.split(marker)
 return '0x'+a.encode().hex()+',(1_($`Q'+marker+')),0x'+b.encode().hex()+'\n'
def pika(s):
 body=line(s)
 assert body.startswith('"') and body.endswith('"')
 return 'print('+dumps(body[1:-1],ensure_ascii=False)+')\n'
def tilde(s):
 assert "'" not in s and '--' not in s and '\n' not in line(s)
 return "='"+line(s)+"'\n>$1\n!\n"
wrap={
 'friston':lambda s:'println('+raw(s)+')\n',
 'sasak':lambda s:'cetak('+raw(s)+')',
 'pikalang':pika,
 'tildeplusplus':tilde,
 'prolog':prolog,
 'k':k,
}
rows=[
 ('friston','Friston','whatsthatsnail/friston',('println(6*7)','42\n')),
 ('sasak','SasakLang','arjunaayasa/sasaklang',('gawe a = 6; cetak(a*7)','42\n')),
 ('pikalang','PikaLang','Waxer59/PikaLang',('print(6*7)','42\n')),
 ('tildeplusplus','TildePlusPlus','GINGER594/TildePlusPlus',('=42\n>&1\n!','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t='"abc"\n' if n=='pikalang' else 'abc\n'
  reg(n,'goteamad'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
wrap["ecal"]=lambda s:dumps(s,ensure_ascii=False).replace(chr(92)+'"',chr(92)+'x22')
def pounce(s):
 assert '"' not in s
 return 'true drop "'+s+'" dup drop\n'
wrap['pounce']=pounce
