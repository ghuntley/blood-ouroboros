def cow(s):
 quote='"' if '"' not in s else "'"
 assert quote not in s
 return 'return '+quote+s+quote
wrap={'cowlang':cow}
labels={'cowlang':['Cowlang','cowlang']}
def register(reg):
 reg('cowlang','teamrustz',['cowlang'],[('return 6 * 7\n','42'),('let a = "example"\nreturn a\n','example')],'crates.io/crates/cowlang/0.1.0')
def finx(s):
 return "'"+s.replace("'","' + \"'\" + '")+"' + ''"
wrap['finx']=finx
