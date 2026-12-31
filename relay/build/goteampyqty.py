def seaeye(s):
 assert s.endswith('\n') and '"' not in s
 return 'print "'+s[:-1]+'"\n'
wrap={'seaeye':seaeye}
labels={'seaeye':['seaeye','willbr/seaeye']}
def register(reg):
 reg('seaeye','python',['-B','/tools/goteampyqty/seaeye.py'],[('print +(35, 7)\n','42\n'),('= a 10\n+= a 7\nprint a\n','17\n'),(seaeye("a'b\\c\n"),"a'b\\c\n")],'github.com/willbr/seaeye')
