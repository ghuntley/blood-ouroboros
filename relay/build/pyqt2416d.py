import shlex
def simpllas(s):
 assert s.endswith('\n')
 return 'out '+shlex.quote(s[:-1])+'\n'
wrap={'simpllas':simpllas}
labels={'simpllas':['SIMPL (las-r)','las-r/simpl']}
def register(reg):
 reg('simpllas','python',['-B','/tools/pyqt2416d/simpllas.py'],[('out * 6 7','42\n'),("set str a 'Hi' out + a '!'","Hi!\n"),(simpllas("a'b\"c\\d\n"),"a'b\"c\\d\n")],'github.com/las-r/simpl')
