from goteaml import line
import teamjsac
def trumplang(s):
 import re
 assert not re.search(r'(?<!\\)(?:\\\\)*"',s)
 return 'RETURN "'+s+'";\n'
def fizz(s):
 t=line(s)
 assert t.isascii() and not any(c in t for c in ['"',chr(92),chr(10)])
 x=teamjsac.Program('print "'+t+'";\n')
 x.target=getattr(s,'target',s)
 return x
def hydro(s):
 a=teamjsac.hydro(s)
 assert a.endswith("}')\n")
 q=chr(92)+'x22'
 return a.replace("console.log('","console.log('print "+q)[:-3]+q+";')\n"
wrap={'trumplang':trumplang,'fizz':fizz}
labels={'trumplang':['TRUMP','AndrewDonelson/TRUMPlang'],'fizz':['Fizz','jesperkha/Fizz']}
def register(reg):
 reg('trumplang','goteamdxtrumplang',[],[('RETURN 6 * 7;','42'),(trumplang('abc\n'),'abc\n')],'github.com/AndrewDonelson/TRUMPlang')
 reg('fizz','goteamdxfizz',[],[('print 6 * 7;','42\n'),(fizz('abc\n'),'abc\n')],'github.com/jesperkha/Fizz')
def ease(s):
 from json import dumps
 return "output('"+dumps(line(s),ensure_ascii=False)[1:-1].replace("'",chr(92)+"'")+"')\n"
