def reyna(s):
 assert s.endswith('\n') and '"' not in s
 return 'print "'+s[:-1]+'";\n'
def shanghai(s):
 assert s.endswith('\n')
 return '嘎讪胡：“'+s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22')+'”。\n'
wrap={'reyna':reyna}
labels={'reyna':['Reyna','abhi3114-glitch/REYNA']}
def register(reg):
 t="ab'\\\ncd\n"
 reg('reyna','python',['-B','/tools/pyqt2416i/reynarun.py'],[('print 6 * 7;\n','42\n'),('fn add(n: int64) -> int64 { return n + 9; } print add(8);\n','17\n'),(reyna(t),t)],'github.com/abhi3114-glitch/REYNA')
