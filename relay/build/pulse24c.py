def encode(s):
 assert s.endswith('\n') and not any(c in s for c in "'\r(){}")
 assert all(line and line[0]!='_' for line in s[:-1].split('\n'))
 return ''.join("pipe '"+line+"' through output \n" for line in s[:-1].split('\n'))
wrap={'piping':encode}
labels={'piping':['Piping','Tanks, nested blocks and filters subset / CPython WASI']}
def register(reg):
 reg('piping','python',['-B','/tools/pulse24c.py'],[("pipe self into g\npipe 3 into g as times\npipe {pipe 'Hi' through output} into g as content\npipe (g) through loop\npipe exit","Hi\n"*3),("pipe self into g pipe 7 into g as prm0 pipe 6 into g as prm1 pipe (g) through mul pipe (g::result) through output","42\n")],'esolangs.org/wiki/Piping')
