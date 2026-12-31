from json import dumps
from goteaml import line
from goteamw import raw,single
def q(s):return dumps(s,ensure_ascii=False)
def us(s):
 return "'"+''.join(('\\u%04x'%ord(c) if c in "\\\"'\n\r\t" else c) for c in s)+"'"
def amrit(s):
 assert s.endswith(' \n')
 return 'print('+raw(s[:-2]+'\n')+')\n'
wrap={
 'amrit':amrit,
 'akari':lambda s:'say('+us(line(s))+') \n',
 'haki':lambda s:'(prn '+raw(s)+')\n',
 'lipi':lambda s:'print('+us(line(s))+');\n',
 'kiwi':lambda s:'write('+q(s)+')\n',
 'shark':lambda s:'puts('+q(line(s))+');\n',
 'vodka':lambda s:raw(s)+' print\n',
 'ivy':lambda s:single(line(s))+'\n',
 'pankti':lambda s:'dekhau('+raw(s)+');\n',
 'krasl':lambda s:'print('+single(line(s))+')\n',
 'sakera':lambda s:'toles '+raw(s)+'\n',
 'luar':lambda s:'print('+single(line(s))+')\n',
}
rows=[
 ('amrit','Amrit','Suryansh-23/amrit',('mana a = 6| print(a*7)|','42 \n')),
 ('haki','haki','zentrope/haki',('(prn (* 6 7))','42\n')),
 ('kiwi','Kiwi','tboronczyk/kiwi',('write(6*7)','42')),
 ('shark','Shark','Orphoros/Shark',('puts(6*7);','42\n')),
 ('vodka','Vodka','hawx/vodka',('"abc" dup print print','abc\nabc\n')),
 ('pankti','Pankti','bauripalash/pankti-old',('show(6*7);','42\n')),
 ('sakera','SakeraLang','taufiqrrahmanidid/SakeraLang',('sango a = 6\ntoles a*7','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t='abc \n' if n=='amrit' else 'abc\n'
  reg(n,'goteamaa'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
wrap['ivy']=lambda s:" '"+''.join('\\x%02x'%ord(c) if c in "()'\\\"\n\r\t" else c for c in line(s))+"'\n"
wrap['lipi']=lambda s:'print('+us(line(s)).encode('ascii','backslashreplace').decode()+');\n'
wrap['vodka']=lambda s:' '+raw(s)+' print\n'
wrap['duso']=lambda s:"'"+q(s)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+"'")+"'\n"
