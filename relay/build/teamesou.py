def hexikos(s):
 assert s.endswith('\n')
 return "print('"+s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\n')+"');\n"
wrap={'hexikos':hexikos}
labels={'hexikos':['Hexlang (ItzRealKosatka)','ItzRealKosatka/hexlang']}
def register(reg):
 reg('hexikos','python',['-B','/tools/teamesou/main.py'],[('print(6*7);','42\n'),("for x in [2,3] { print(x*x); }",'4\n9\n'),(hexikos("a 'b'\nЖ\n"),"a 'b'\nЖ\n")],'github.com/ItzRealKosatka/hexlang/tree/f96f0099129ca20c93e993a472c7c21ae6974962')
