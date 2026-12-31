def solcc(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace("'","\\039").replace('\n','\\n').replace('\r','\\r').replace('$','\\036').replace('#','\\035')
 t=t.replace(' ','\\032').replace('\t','\\009')
 return "/* $ */ fn emit(t) { print(t) } emit('"+t+"')\n"
wrap={'solcc':solcc}
labels={'solcc':['Sol (NihilisticPuffin)','NihilisticPuffin/Sol']}
def register(reg):
 reg('wanda','lua',['/tools/teamluag/wanda.lua'],[
  ('6 7 $ *','42 $\n'),
  ('$ : $ sq -> $ dup * ; 8 sq','64 $\n'),
  (wanda('/* $ */ abc\n'),'/* $ */ abc\n')],'github.com/catseye/Wanda')
 reg('solcc','lua',['/tools/teamluag/solcc.lua'],[
  ('fn times(x) { return x * 7 } print(times(6))\n','42\n'),
  ('local x = 42 print("hello ${x}")\n','hello 42\n'),
  (solcc('abc\n'),'abc\n')],'github.com/NihilisticPuffin/Sol')

def wanda(s):
 assert s.startswith('/* $ */ ') and s.endswith('\n') and s[:-1]==' '.join(s.split())
 return '/* $ : $ emit -> '+s[3:-1]+' ; emit\n'
wrap['wanda']=wanda
labels['wanda']=['Wanda','catseye/Wanda']
