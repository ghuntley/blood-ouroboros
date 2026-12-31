from json import dumps
def kleenestar(s):
 assert s.endswith('\n') and '\r' not in s and '\t' not in s
 return ''.join('print '+dumps(line,ensure_ascii=False)+'\n' for line in s[:-1].split('\n'))
wrap={'kleenestar':kleenestar}
labels={'kleenestar':['Kleene Star','Pratham71/kleene-star']}
def register(reg):
 reg('kleenestar',"teamrustmd",[],[('let d = minimize(/(0|1)*01/)\nprint d accepts "1101"', 'true\n'), ('print "Hi"', 'Hi\n'), ('print "a"\nprint "b"', 'a\nb\n')],'github.com/Pratham71/kleene-star')
