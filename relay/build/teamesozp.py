def abstracttw(s):
 assert s.endswith('\n')
 text=s[:-1]
 for c in '%'+chr(34)+chr(39)+'\\$\n\r':
  text=text.replace(c,'%%%02X'%ord(c))
 return "匯入 URL。銳評 URL::解碼（'"+text+"'）。\n"
wrap={'abstracttw':abstracttw}
labels={'abstracttw':['Abstract Lang','lol40560/abstract-lang']}
def register(reg):
 reg('abstracttw','python',['-B','/tools/teamesozp/main.py'],[('銳評 6 * 7。','42\n'),('銳評 「嗨」。','嗨\n'),(abstracttw('abc"test\n'),'abc"test\n')],'github.com/lol40560/abstract-lang/tree/8879e965ce9d169015f5e7e4a23ab1bd3e3ac263')
