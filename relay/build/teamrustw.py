from pathlib import Path
D='__INSERT_TABLE__'
def low(c):
 return ''.join('1'+b+'11' for b in f'{ord(c):08b}')
def tile(s):
 return '1110'*(8*len(s))+'11\n'+''.join(map(low,s))+'01'
def expand(d):
 from blocks import wrap,order
 group=next(g for _,g in order(True) if 'bifunge' in g.split())
 *names,anchor=group.split()
 s=(Path(__file__).parent/'anchors'/(anchor+'.in')).read_text()
 for name in reversed(names):
  if name=='bifunge':return tile(s.replace(D,d))
  s=wrap[name](s)
 raise ValueError(group)
class Grid(str):
 def __new__(cls,s):
  assert s.isascii() and s.count(D)==1
  item=str.__new__(cls,D)
  item.target=s
  return item
def abswrap(item):
 s=item.target
 assert "'" not in s and '@' not in s
 a=','.join("'"+c+"':'"+low(c)+"'" for c in sorted(set(s+'0123456789abcdefX'))).replace(chr(92),'@')
 return "x='"+s.replace(chr(92),'@')+"';a={"+a+"}; t=[];for i in 0..(x.len()-1){t.push(a[x[i]])};'1110'.repeat(8*x.len())+\"11\\n\"+t.join('')+'01'"
wrap=dict(bifunge=Grid,abs=abswrap)
rows=[
 ('bifunge','Bifunge',(tile('A'),'A'),(tile('B').replace('0','@').replace('1','A'),'B')),
 ('unsquare','Unsquare',('IA'+'+'*32+'Po','A'),('IAxxxxxPo',' ')),
]
labels={n:[name,'Ouroboros Rust'] for n,name,*_ in rows}
def register(reg):
 for n,_,a,b in rows:
  reg(n,'teamrustw',[n],[a,b],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+n)
