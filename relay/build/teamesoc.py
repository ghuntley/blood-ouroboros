import teamrustjz,teamrustmu
def dtm(s):
 assert s.startswith('["util.concat",') and s.endswith(']')
 return '!!DTM set tape [1,'+s[15:]+' set state A A{1,"util.concat",Z,H}\n'
wrap={'eze':lambda s:teamrustjz.eze(s).removesuffix('\n'),
      'josie':lambda s:teamrustmu.josie(s).removesuffix('\n'),'turingcode':dtm}
labels={'turingcode':['Turing Code','bangyen/esolangs']}
def register(reg):
 reg('turingcode','python',['-B','/tools/teamesoc/main.py'],[
 ('!!DTM set tape [1,1] set state A A{1,0,R,A|0,1,L,H}','[1]'),
 ('!!DTM set state A A{0,"a",L,B} B{0,2,Z,H}','[2,"a"]'),
 (dtm('["util.concat","Hi"]'),'["util.concat","Hi"]')
 ],'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/turing_code')
