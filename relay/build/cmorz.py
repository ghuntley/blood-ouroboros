def emit(s):
 assert s.endswith('\n')
 v=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'print("'+v+'")\n'
wrap={'mew':emit,'yue':emit}
labels={'mew':['Mew','i7looo/mew'],'yue':['Yue','bagasjs/yue']}
def register(reg):
 reg('mew','cmorzmew',[],[('print(6*7)\n','42\n'),('if 4 > 3 then print(5+3) end\n','8\n'),(emit('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/i7looo/mew')
 reg('yue','cmorzyue',[],[('print(6*7)\n','42\n'),('var a=5;print(a+3)\n','8\n'),(emit('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/bagasjs/yue')
