def mil(s):
 assert s.endswith('\n')
 return '"'+s[:-1].replace('"','" 34 "').replace("'",'" 39 "').replace('\n','" 10 "')+'" $\n'
def dio(s):
 assert s.endswith('\n') and '"' not in s and "'" not in s
 return "STD->out('"+s[:-1]+"')\n"
wrap={'dio':dio,'mil':mil}
labels={'dio':['Dio','Treechcer/DIO'],'mil':['Mil','tsklxiv/mil']}
def register(reg):
 reg('dio','cmorxdio',[],[('STD->out(6*7)\n','42.0\n'),('STD->SUMOUT(3,5)\n','8.0\n'),(dio('a\\bc\nd\n'),'a\\bc\nd\n')],'github.com/Treechcer/DIO')
 reg('mil','cmorxmil',[],[('6 7 * .\n','42\n'),('5 d + .\n','10\n'),('6 sa 7 la * .\n', '42\n'), ('5 sa 9 sb la . lb .\n', '5\n9\n'), ('23 1360 - . 2 13 % . 3 12 / .\n', '1337\n1\n4\n'), ('40 50 < . 50 40 <= . 50 50 = . 50 50 = ! . 30 40 != .\n', '0\n1\n1\n0\n1\n'), ('6 6 >= . 1 2 > . 6 6 != .\n', '1\n1\n0\n'),(mil('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/tsklxiv/mil')
