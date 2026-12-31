def zoe(s):
 assert "'" not in s and s.endswith("\n")
 return "writeln '"+s[:-1]+"'\n"
wrap={'zoe':zoe}
labels={'zoe':['Zoe','jamesrayman/Zoe']}
def register(reg):
 reg('zoe','python',['-B','/tools/pymuz7/start.py'],[('x := 6; writeln x * 7\n','42\n'),("write [['a', 3], 5, 'hello']\n",'[[a, 3], 5, hello]'),(zoe('A\nB\n'),'A\nB\n')],'github.com/jamesrayman/Zoe')
