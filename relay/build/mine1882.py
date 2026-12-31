import re
def ivory(s):
 assert s.endswith('\n') and ' '.join(s.split())+'\n'==s and '\\"' not in s.split()
 return 'print " '+s[:-1]+' "\n'
def saify(s):
 assert s.endswith('\n')
 parts=re.split(r'(?<=[\\])(?=[ntrbf])',s[:-1])
 def escape(x):
  return x.replace('\\','\\\\').replace('"',r'\"').replace("'",r"\'").replace('\n',r'\n').replace('\t',r'\t')
 return ''.join('output "'+escape(x)+'"\n' for x in parts)+'output endl\n'
wrap={'ivory':ivory,'saify':saify}
labels={'ivory':['Ivory','scuzzles/ivory-lang'],'saify':['Saify','aratakileo/saify']}
def register(reg):
 reg('ivory','python',['-B','/tools/mine1882/iv.py'],[('var n = " seven "\nprint n\n','seven\n'),('sequence hello {\nprint " hello "\n}\nsequence.use hello\n','hello\n'),(ivory('a"b\\c d\n'),'a"b\\c d\n')],'github.com/scuzzles/ivory-lang/tree/e35a58f2796b3292491f7a712603a72c767b659f')
 reg('saify','python',['-B','/tools/mine1882/sa.py'],[('set val 6\nuse val\n* 7\nenduse\noutput val endl\n','42\n'),('set n 8\noutput n endl\n','8\n'),(saify('a"b\\c\\nd\n'),'a"b\\c\\nd\n')],'github.com/aratakileo/saify/tree/d1eced37e4ceb695efe77a35b11977011c7cd517')
