import re
def encode(s):
 assert s.endswith('\n') and '\r' not in s
 def expression(t):
  parts=re.findall(r'[^"]+|"',t)
  return ','.join("'"+v+"'" if v=='"' else '"'+v+'"' for v in parts) or '""'
 return ''.join('do print '+expression(line)+';\n' for line in s[:-1].split('\n'))
wrap={'zimpl':encode}
labels={'zimpl':['Zimpl','Zimpl parameter, set and do statement subset / Python WASI']}
controls=[
 ('param k := 6; do print "value=",k*7;\n','value=42\n'),
 ('set S := {1,2,3,4}; do print sum <i> in S : i*i;\n','30\n'),
 ('set I := {2,4,6}; do forall <i> in I with i > 2 do print "n=",i;\n','n=4\nn=6\n'),
 ('set S := {3,4,5}; do check card(S) == 3; do print card(S);\n','3\n'),
 (encode('a"b\\c\nd\t%{}\n'),'a"b\\c\nd\t%{}\n')]
def register(reg):
 reg('zimpl','python',['-B','/tools/orbit12b/zimpl.py'],controls,'github.com/scipopt/zimpl/tree/4ccb58b713111abb0f8f82f3667eea9df3c4fe46')
