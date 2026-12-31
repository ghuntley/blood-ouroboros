from goteaml import line
def voltascript(s):
 t=line(s)
 assert '"' not in t and '\n' not in t
 return 'log("'+t+'")\n'
wrap={'voltascript':voltascript}
labels={'voltascript':['Voltascript','CommandBeat/voltascript-prototype']}
def register(reg):
 reg('voltascript','python',['-B','/tools/pymuz47/start.py'],[("var x = 42\nlog($x)\n",'42.0\n'),("log(10)\nlog(~10)\n",'10.0\n10\n10.0\n'),(voltascript("a'b\\z\n"),"a'b\\z\n")],'github.com/CommandBeat/voltascript-prototype')
def zink_literal(s):
 t=line(s)
 assert '\n' not in t
 q=t.replace(chr(92),chr(92)*2).replace("'",r"\'").replace(chr(34),r'\x22').replace(chr(96),r'\x60')
 return "<| "+chr(96)+"'"+q+"'"+chr(96)+"\n"
def ypsh_clean(s):
 from pymuz33 import ypsh_compact
 return ypsh_compact(s).replace(chr(96),r'\x60')
