def evalx(s):
 assert s.endswith('\n') and '"' not in s
 return '"'+s[:-1]+'"\n'
wrap={'evalx':evalx}
labels={'evalx':['EvalX','reenigneesrever92/evalx-rs']}
def register(reg):
 reg('evalx','teamrustne',[],[('6*7','42\n'),('"Hi"','Hi\n'),('6==6','true\n')],'github.com/reenigneesrever92/evalx-rs')
def lsxlang(s):
 from json import dumps
 assert s.endswith('\n')
 text=dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\u0022').replace("'",r'\u0027')
 return "component Relay { render { return '"+text+"'; } } console.log(Relay());\n"
