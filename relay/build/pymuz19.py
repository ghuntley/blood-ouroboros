from goteaml import line
def zx(s):
 t=line(s)
 assert len(t.splitlines())==1 and '|' not in t and t not in ('v>a','v>b','v>c')
 return 'pt|'+t+'\n'
wrap={'zx':zx}
labels={'zx':['ZX','azure-tec/ZX']}
def register(reg):
 reg("whichcraft","python",["-B","/tools/pymuz19/wc.py"],[("SUMMON x\nTRANSMUTE x TO 6 REPLICATED WITH 7\nSCROLL REVELATION x\n","42\n"),("NEW INCANTATION twice n\nSCROLL REVELATION n CONJURED WITH n\nINCANTATION CLOSURE\nINCANTATION twice 5\n","10\n"),(whichcraft("a\"b\n"),"a\"b\n")],"github.com/Emaryllis/WhichCraft")
 reg('zx','python',['-B','/tools/pymuz19/zx.py'],[('m*|6|7|a\npt|v>a\n','42\n'),('jt|hello|!|c\npt|v>c\n','hello!\n'),(zx('literal\n'),'literal\n')],'github.com/azure-tec/ZX')
def whichcraft(s):
 t=line(s)
 for k in ('CONJURED WITH','NOT DESTINED AS','DESTINED AS','EVANESCED WITH','REPLICATED WITH','DISSEVERANCED WITH','INFERIOR TO','SUPERIOR TO','AN EMPTY BAG','SCROLL REVELATION '):
  assert k not in t
 return 'SCROLL REVELATION '+repr(t)+'\n'
wrap.update(whichcraft=whichcraft)
labels['whichcraft']=['WhichCraft','Emaryllis/WhichCraft']
