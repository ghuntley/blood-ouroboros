def sockz(s):
 assert '"' not in s and '\r' not in s
 return ' CR '.join('"'+v+'"' for v in s.split('\n'))+'\n'
wrap={'sockz':sockz}
labels={'sockz':['SockZ','Original big-integer stack interpreter / WASI Python']}
def register(reg):
 reg('sockz','python',['-B','/tools/nova55a/run.py'],[
 ('6 fac PRINT END #fac COPY SKIP>0 stop COPY 1 - fac * END .stop DROP 1 END','720'),
 ('-7 3 / PRINT "," PRINT CR','-2,-1\n'),
 ('1 100 << COPY LOG2 PRINT CR HPRINT','100\n1'+'0'*25),
 ('3 .down COPY PRINT 1 - COPY SKIP=0 down DROP','321'),
 (sockz('abc; !\n123\n'),'abc; !\n123\n')],'esolangs.org/wiki/SockZ')
