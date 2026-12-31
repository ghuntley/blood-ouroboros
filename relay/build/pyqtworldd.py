def sophie(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return "begin: join(['"+s[:-1].replace("'", "',chr(39),'")+"']); end.\n"
wrap={'sophie':sophie}
labels={'sophie':['Sophie','Beth Kjos / kjosib/sophie']}
def register(reg):
 t="a'\\b:cd\n"
 reg('sophie','python',['-B','/tools/pyqtworldd/sophierun.py'],[('begin: 6 * 7; end.\n','42\n'),('begin: 8 + 9; end.\n','17\n'),(sophie(t),t)],'github.com/kjosib/sophie')
