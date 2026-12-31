from json import dumps as q
def rock(s):
 assert s.endswith('\n') and '"' not in s
 return 'present "'+s[:-1]+'"\n'
wrap={'rockscript':rock,'backtape':lambda s:'show! '+q(s).replace('{',r'\{').replace('}',r'\}')}
rows=[
 ('backtape','BackTape','backtape','github.com/BackTape-Language/backtape',('show! 6 * 7','42'),('show! "hi"','hi')),
 ('guryvsr','gur yvsr','guryvsr','github.com/placeholded/gur-yvsr',('#65Ufs#66Ufs.','AB'),('#42Ufi.','42')),
 ('rockscript','Rockscript','rockscript-core','crates.io/crates/rockscript-core',('present 6 mate with 7','42\n'),('present "hi"','hi\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustm',[n],[a,b],url)
D='__INSERT_TABLE__'
def gur(c):
 return '#'+str(ord(c))+'Ufs'
class Tape(str):
 def __new__(cls,s):
  assert s.count(D)==1 and s.isascii()
  body=D.join(''.join(map(gur,part)) for part in s.split(D))
  item=str.__new__(cls,body+'.\n')
  item.target=s
  return item
def present(tape):
 item=str.__new__(Tape,rock(tape))
 item.target=tape.target
 return item
def koto(s):
 assert '"###' not in s.target
 return 'x = r###"'+s.target+'"###\n'+q('present "')+' + x.bytes().each(|n| "#{n}Ufs").to_string() + '+q('."\n')
wrap.update(koto=koto,rockscript=present,guryvsr=Tape)
