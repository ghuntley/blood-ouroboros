from json import dumps
from goteaml import line
def raw(s):
 assert '"' not in s
 return '"'+line(s)+'"'
def bpp(s):
 assert '#' not in s and '\n' not in line(s)
 return raw(s)+'\n'
def mars(s):
 # Encode the inner quoted literal with Mars printf.
 if '"' not in s:return 'println('+raw(s)+');\n'
 a,b,c=line(s).split('"')
 assert '%' not in a+c and '\\' not in b
 return 'printf("'+a+'%q'+c+'","'+b+'");println("");\n'
wrap={
 'mars':mars,
 'bpp':bpp,
 'sunda':lambda s:'cetakkeun('+raw(s)+');\n',
 'polo':lambda s:'print('+dumps(line(s),ensure_ascii=False)+')\n',
}
rows=[
 ('mars','Mars','Anthony4m/mars',('println(6*7);','42\n')),
 ('bpp','B++','Nv7-GitHub/bpp',('[CONCAT "foo" "bar"]','foobar\n')),
 ('sunda','SundaLang','bromanprjkt/sundalang',('tetep x = 6; cetakkeun(x * 7);','42\n')),
 ('polo','Polo','tobibamidele/polo-lang',('print(6*7)','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  target='say("abc")\n' if n=='mars' else 'abc\n'
  reg(n,'goteamw'+n,[],[a,(wrap[n](target),target)],'github.com/'+url)
def single(s):
 return "'"+s.replace('\\','\\\\').replace('"','\\x22').replace('#','\\x23').replace("'","\\x27").replace('\n','\\n')+"'"
wrap.update({
 'sh':lambda s:"printf %b '"+s.replace('\\','\\\\').replace('"','\\042').replace("'","'\\''").replace('\n','\\n')+"'\n",
 'gravity':lambda s:'func main(){System.print('+single(line(s))+');}\n',
 'berry':lambda s:'print('+single(line(s))+')\n',
})
