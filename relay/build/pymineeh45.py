def euphoria(s):
    return 'puts(1,"'+s.translate(str.maketrans({'\\':r'\\','"':r'\"','\t':r'\t','\n':r'\n','\r':r'\r'}))+'")\n'
wrap={'euphoria':euphoria}
labels={'euphoria':['Euphoria','Independent Euphoria integer and sequence interpreter']}
files={'euphoria':'run'}
samples={'euphoria':[('integer x = 0\nfor i = 1 to 6 do x = x + i end for\n? x * 2\n','42\n'),('sequence s = {64,65} + 1\nputs(1,s & 10)\n','AB\n'),('constant t = "Yes"\nif length(t) = 3 then puts(1,t[2]) else puts(1,33) end if\n','e')]}
def register(reg):
    reg('euphoria','python',['-B','/tools/pymineeh45/run.py'],samples['euphoria'],'github.com/OpenEuphoria/euphoria/blob/fdac8fd9a58d53ac08156143ea376df06a614195/docs/syntax.txt')
