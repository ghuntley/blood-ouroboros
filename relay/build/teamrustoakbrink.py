def oakbrink(s):
 return "(+ '' '"+s.replace('\\','\\\\').replace("'","\\'")+"')\n"
wrap={'oakbrink':oakbrink}
labels={'oakbrink':['Oak (Timothy Brink)','timothybrink/oak 0.2.0']}
def register(reg):
 reg('oakbrink','teamrustoakbrink',[],[('(* 6 7)','42'),('(/x .(+ x 9) 4)','13'),(oakbrink("a'b\\c\nd\n"),"a'b\\c\nd\n")],'github.com/timothybrink/oak')
