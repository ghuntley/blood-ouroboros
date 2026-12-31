def sesan(s):
 assert s.endswith('\n')
 text=s[:-1]
 chunks=[]
 part=[]
 for i,ch in enumerate(text):
  if ch=="'" or ch=='\\':
   if part:chunks.append("'"+''.join(part)+"'");part=[]
   chunks.append('"\'"' if ch=="'" else "'\\\\'")
  else: part.append(ch)
 if part:chunks.append("'"+''.join(part)+"'")
 while len(chunks)>12:
  chunks=["("+"+".join(chunks[i:i+8])+")" for i in range(0,len(chunks),8)]
 return "__builtin_print(["+'+'.join(chunks)+"],\"\\n\");\n"
wrap={'sesan':sesan}
labels={'sesan':['Sesan','yulmwu-archive/sesan / QuickJS']}
def register(reg):
 reg('sesan','qjs',['--std','--script','/tools/teamjsmineqt-sesan.js'],[('let x=6; __builtin_print([x*7],"\\n");','42\n'),('let f=func(x){return x+x;};__builtin_print([f(5)],"\\n");','10\n')],'github.com/yulmwu-archive/sesan/tree/83968967d638660202dc595aa6ad6d6e33ef428c')
