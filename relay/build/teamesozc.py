def teasharp(s):
 assert s.endswith('\n')
 assert '\\n' not in s and '\n' not in s[:-1] and s[:-1]==s.rstrip()
 return 'Print '+s
wrap={'teasharp':teasharp}
labels={'teasharp':['TeaSharp','shreder95ua/teasharp']}
def register(reg):
 reg('teasharp','python',['-B','/tools/teamesozc/main.py'],[('Print Hello world!\n','Hello world!\n'),('Cookie\n','Thanks a bunch for a cookie to my tea!\n'),('print a\\nb\n','a\nb\n')],'github.com/shreder95ua/teasharp/tree/633d6be4ae957beaae68ef41fc7f06e783fddbd6')
