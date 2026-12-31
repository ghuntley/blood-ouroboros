from json import dumps
from goteaml import line
def q(s):return dumps(s,ensure_ascii=False)
def plain(s):
 assert '\\' not in s
 return q(s)
def islisp(s):
 parts=[];args=[]
 for c in s:
  if c in '"\\':
   parts.append('~A')
   args.append('(convert '+str(ord(c))+' <character>)')
  else:parts.append({'\n':'~%','~':'~~'}.get(c,c))
 return '(format (standard-output) "'+''.join(parts)+'" '+' '.join(args)+')'
wrap={
 'islisp':islisp,
 'gomad':plain,
 'hummus':lambda s:'(if true '+plain(s)+' "")',
 'vanta':lambda s:'print('+q(line(s))+')\n',
}
rows=[
 ('islisp','ISLisp','islisp-dev/iris',('(format (standard-output) "~A" (* 6 7))','42')),
 ('gomad','Gomad','shawarma10/gomad',('(+ 20 22)','42')),
 ('hummus','Hummus','Azer0s/Hummus',('(if false "no" 42)','42')),
 ('vanta','Vanta','vantamaxx/vanta',('print(6 * 7)','42\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:
  t='abc\n' if n=='vanta' else 'abc'
  reg(n,'goteamaf'+n,[],[a,(wrap[n](t),t)],'github.com/'+url)
