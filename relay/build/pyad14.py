def comor(s):
 assert s.endswith('\n')
 level=0
 for c in s:
  level+=(c=='[')-(c==']')
  assert level>=0
 assert level==0
 return '['+s[:-1]+'] println\n'
wrap={'comor':comor}
labels={'comor':['comor','petermydlo/comor']}
def register(reg):
 reg('comor','python',['-B','/tools/pyad14/run.py'],[('6 7 * println','42\n'),('3 dup + println','6\n'),(comor('a [b]\n#x\n'),'a [b]\n#x\n')],'github.com/petermydlo/comor')
