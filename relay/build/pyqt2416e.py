def solsecond(s):
 assert s.endswith('\n')
 return 'print("'+s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22')+'")\n'
wrap={'solsecond':solsecond}
labels={'solsecond':['SOL (SecondOrderLang)','Sava-cba/sollang']}
def register(reg):
 reg('solsecond','python',['-B','/tools/pyqt2416e/solsecond.py'],[('declare x = 6\nprint(x * 7)','42\n'),('print(34 // 2)','17\n'),(solsecond('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/Sava-cba/sollang')
