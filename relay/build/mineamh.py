def amharicpl(s):
 assert s.endswith('\n')
 return 'ማተም "'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'"\n'
wrap={'amharicpl':amharicpl}
labels={'amharicpl':['Amharic Programming Language','eyobbegashaw/Amharic-Programming-Language-']}
def register(reg):
 reg('amharicpl','python',['-B','/tools/mineamh/run.py'],[('ማተም 6 * 7\n','42\n'),('ማተም "ሰላም"\n','ሰላም\n'),(amharicpl('π " \\r \nnext\n'),'π " \\r \nnext\n')],'github.com/eyobbegashaw/Amharic-Programming-Language-/tree/05ff8b1db51db7f5eaf3943988857e05ad55e531')
