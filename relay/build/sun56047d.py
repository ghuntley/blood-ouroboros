def fp(s):
 assert s.startswith('H1') and s.replace('__INSERT_TABLE__','').isalnum()
 return '1@[%'+s+',id]:0'
wrap={'berkfpsun47':fp}
labels={'berkfpsun47':['Berkeley FP','4.2BSD FP integer and atom operations, functional forms / CPython WASI']}
negative='1@[%abc,id:5'
def register(reg):
 reg('berkfpsun47','python',['-B','/tools/sun56047d/fp.py'],[('*:<6 7>','42'),('+@[1,3]:<8 3 4>','12'),('2@[id,%Blue]:Red','Blue'),('1@2:<A <B C>>','B')],'www.tuhs.org/cgi-bin/utree.pl?file=4.2BSD/usr/doc/fp/manCh2.rno')
