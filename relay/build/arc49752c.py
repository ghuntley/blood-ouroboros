def cdiloi(s):
 assert s and not s.startswith('@') and len(s.split())==1 and s.strip()==s
 return 'OUT '+s
wrap={'cdiloi':cdiloi}
labels={'cdiloi':['CDILOI','Original variable string and branch interpreter / CPython WASI']}
controls=[('CONC A B x\nCONC @x @X y\nOUT @y','ABAB'),('DEL Hello y z\nOUT @z\nOUT @y','elloH'),('CONC A BC x\nLBL L\nDEL @x c x\nCONC @c @r r\nIF @x @e done\nIF 1 1 L\nLBL done\nOUT @r','CBA'),(cdiloi('123ABC'),'123ABC')]
negative='OUT'
def register(reg):reg('cdiloi','python',['-B','/tools/arc49752c/run.py'],controls,'esolangs.org/wiki/CDILOI')
