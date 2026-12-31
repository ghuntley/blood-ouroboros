def luxkim(s):
 assert s.endswith("\n") and chr(34) not in s
 return 'fn Prism() { emit "'+s[:-1].replace(chr(10),'"; emit "')+'"; }\n'
wrap={'luxkim':luxkim}
labels={'luxkim':['Lux','kimkim480/lux']}
def register(reg):
 reg('luxkim','teamrustlux',[],[('fn Prism() { emit 6 * 7; }','42\n'),('fn Prism() { emit "Hi"; }','Hi\n')],'github.com/kimkim480/lux')
def vow(s):
 assert s.endswith('\n') and '~LT~' not in s and '~LB~' not in s
 t=s[:-1].replace(chr(96),'~LB~').replace('"','~LT~')
 return 'print(replace(replace(`'+t+'`,`~LT~`,chr(34)),`~LB~`,chr(96)))\n'
def nxl_single(s):
 assert s.endswith('\n')
 v=s[:-1]
 expr='{}'
 if chr(96) in v:
  assert 'hh000hh' not in v
  v=v.replace(chr(96),'hh000hh')
  expr="replace({},'hh000hh',from_char_code(96))"
 for char in ('\\','"',"'"):
  mark="~L"+str(ord(char))+"~"
  assert mark not in v
  v=v.replace(char,mark)
  expr="replace("+expr+",'"+mark+"',from_char_code("+str(ord(char))+"))"
 return "print("+expr.replace('{}',"'"+v+"'")+")\n"
