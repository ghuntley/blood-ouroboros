import json
def prut(s):
 assert s.endswith('\n') and '"' not in s
 return 'say "'+s[:-1]+'"\n'
def mavrix(s):
 assert s.endswith('\n')
 text=s[:-1].encode('unicode_escape').decode('ascii').replace("'",r'\x27').replace('"',r'\x22')
 return "say '"+text+"'\n"
def nexthon(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'prut':prut,'mavrix':mavrix,'nexthon':nexthon}
labels={'prut':['Prut','RedlandsOne/Prut'],'mavrix':['Mavrix','CanavarIT/mavrix'],'nexthon':['NEXTHON','Nexform-star/NEXTHON']}
def register(reg):
 for key,r,tests in [
 ('prut','prun.py',[('set x = 6\nsay x * 7\n','42\n'),('if 3 > 2\n say "yes"\nend\n','yes\n')]),
 ('mavrix','mrun.py',[('set n = 6\nsay n * 7\n','42\n'),('repeat 2 times\n say "go"\nend\n','go\ngo\n')]),
 ('nexthon','nrun.py',[('var n = 6\nprint(n * 7)\n','42\n'),('function inc(x) {\n return x + 1\n}\nprint(inc(4))\n','5\n')])]:
  reg(key,'python',['-B','/tools/pymmp26/'+r],tests+[(wrap[key]("a'b\\n\n"),"a'b\\n\n")],'github.com/'+labels[key][1])
