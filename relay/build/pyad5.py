def blorp(s):
 assert chr(0) not in s
 pieces=s.split('"')
 return '0'+'65*4+'.join('"'+p+'"' for p in reversed(pieces))+'[,]x\n'
wrap={'blorp':blorp}
labels={'blorp':['Blorp','muse-ai-account/blorp']}
def register(reg):
 reg('blorp','python',['-B','/tools/pyad5/run.py'],[('67*.','42'),('3[d.1-]x','321'),(blorp('a"b\nc\n'),'a"b\nc\n')],'github.com/muse-ai-account/blorp')
