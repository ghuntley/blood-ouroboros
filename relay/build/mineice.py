from shlex import quote
def ice(s):
 assert s.endswith('\n') and s[:-1] and '\n' not in s[:-1] and not s.startswith('$')
 return 'print '+quote(s[:-1])+'\n'
wrap={'ice':ice}
labels={'ice':['Ice','JakeRoggenbuck/ice']}
def register(reg):
 reg('ice','python',['-B','/tools/mineice/run.py'],[('int 6\nint 7\ncalc $0 * $1\nprint $2','42\n'),('str hello\nprint $0','hello\n'),(ice('a"b\\c d\n'),'a"b\\c d\n')],'github.com/JakeRoggenbuck/ice/tree/dacec91234872fb9f1c1820d69576845233ce67c')
