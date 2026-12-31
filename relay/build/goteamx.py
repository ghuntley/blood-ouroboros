from json import dumps
from goteaml import line
from goteamw import raw
def delang(s):
 s=line(s)
 assert s.startswith("'") and s.endswith("'") and "'" not in s[1:-1] and '"' not in s
 return 'logs("'+s[1:-1]+'");\n'
def single(s):
 return "'"+dumps(s,ensure_ascii=False)[1:-1].replace('\\"','\\x22').replace("'","\\x27")+"'"
wrap={
 'azula':lambda s:'print('+raw(s)+');\n',
 'dao':lambda s:'puts('+raw(s)+');\n',
 'delang':delang,
 'tlps':lambda s:'print('+dumps(s,ensure_ascii=False)+');\n',
 'shasta':lambda s:single(s)+'\n',
 'imba':lambda s:'console.log '+single(line(s))+'\n',
 'hangul':lambda s:'출력('+single(line(s))+')\n',
}
rows=[
 ('azula','Azula','OisinA/Azula',('int x=6;print(x*7);','42\n')),
 ('dao','Dao (.dao, Joephon)','joephon/dao-go',('var x=6;puts(x*7);','42\n')),
 ('delang','Delang','Mostafa-DE/delang',('logs(6*7);','42\n')),
 ('tlps','TLPS','goropikari/tlps',('var x = 6\nprint(x*7)\n','42')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t="'abc'\n" if n=='delang' else "abc\n"
  reg(n,'goteamx'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)

# Delang's logs prints strings with single quotes, which are part of Shasta's source.
def delang_compact(s):
 import re
 body=delang(s)[6:-4]
 assert body==s[1:-2]
 pieces=re.split(r'(\\{32,})',body)
 if len(pieces)==1:return delang(s)
 width=max(map(len,pieces[1::2])).bit_length()
 names=['slash'+chr(97+j) for j in range(width)]
 decl='let '+names[0]+'="'+chr(92)+'";'
 for v,w in zip(names,names[1:]):decl+='let '+w+'='+v+'+'+v+';'
 terms=[]
 for i,p in enumerate(pieces):
  if i%2:terms.extend(name for j,name in enumerate(names) if len(p)&(1<<j))
  elif p:terms.append('"'+p+'"')
 def build(a,b):
  if b-a==1:return terms[a]
  mid=(a+b)//2
  return '('+build(a,mid)+'+'+build(mid,b)+')'
 return decl+'logs('+build(0,len(terms))+');\n'
wrap['delang']=delang_compact
