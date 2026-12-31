def ewemoh(s):
 assert '⏩' not in s
 lines=s.split('\n')
 out=[]
 for i,line in enumerate(lines):
  if not line and i==len(lines)-1:break
  assert line and not line.startswith('📦')
  out.append(('🖨️🔚' if i==len(lines)-1 else '🖨️')+'⏩'+line+'\n')
 return ''.join(out)
wrap={'ewemoh':ewemoh}
labels={'ewemoh':['🐑Ⓜ️😮🧀','qpx5997/ewemohcheese']}
def register(reg):
 reg('ewemoh','python',['-B','/tools/mineewe/run.py'],[('📦⏩x⏩🔢6\n✖️⏩x⏩7\n🖨️⏩📦x\n','42\n'),('📦⏩v⏩moss\n🖨️🔚⏩📦v\n🖨️⏩!\n','moss!\n'),(ewemoh('a"b\\q\nπ'),'a"b\\q\nπ')],'github.com/qpx5997/ewemohcheese/tree/9204eb9a7e21309a3614c4890c0558729cdcf39e')
