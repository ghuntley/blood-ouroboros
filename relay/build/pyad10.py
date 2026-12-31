from json import dumps
def line(s):
 assert s.endswith('\n') and not any(c in s for c in '\r\b\f')
 return dumps(s[:-1],ensure_ascii=False)
def crescent(s):return 'print '+line(s)+'\n'
def djonglang(s):return 'print('+line(s)+')\n'
wrap={'crescent':crescent,'djonglang':djonglang}
labels={'crescent':['Crescent','lunarjjo/crescent'],'djonglang':['DjongLang','sahabatservice/DjongLang']}
def register(reg):
 for n,f,x,y in [('crescent','cres','let x = 6\nprint x * 7','print 2 + 3'),('djonglang','djong','let x = 6\nprint(x * 7)','print(2 + 3)')]:
  reg(n,'python',['-B','/tools/pyad10/'+f+'.py'],[(x,'42\n'),(y,'5\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
