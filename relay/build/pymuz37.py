from goteaml import line
def zerozero(s):
 t=line(s)
 assert '"' not in t and '\n' not in t
 return 'let payload == "'+t+'" say payload\n'
def uk_single(s):
 t=line(s)
 assert '\n' not in t
 return "написати('"+t.replace(chr(92),chr(92)*2).replace("'",r"\'").replace('"',r'\x22')+"')\n"
wrap={'zerozero':zerozero}
labels={'zerozero':['ZeroZero','adithyasrivatsa/ZeroZero']}
def register(reg):
 reg('zerozero','python',['-B','/tools/pymuz37/start.py'],[('let n == 42\nsay n\n','42\n'),('let x == "abc" let y == x say y say x\n','abc\nabc\n'),(zerozero("a'b\\z\n"),"a'b\\z\n")],'github.com/adithyasrivatsa/ZeroZero')
