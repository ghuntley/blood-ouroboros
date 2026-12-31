def plutogarby(s):
 assert s.endswith('\n') and chr(96) not in s
 return 'print '+chr(96)+s[:-1]+chr(96)+'\n'
wrap={'plutogarby':plutogarby}
labels={'plutogarby':['Pluto (Garby)','zac-garby/pluto-lang']}
def register(reg):
 reg('plutogarby','python',['-B','/tools/teamesoyd/main.py'],[('print (6 * 7)\n','42.0\n'),('print "Hi" without newline\n','Hi'),(plutogarby('literal\\n\n'),'literal\\n\n')],'github.com/zac-garby/pluto-lang/tree/bca0f8b223a69a1ad81706d2ae3aadd97df998c6')
