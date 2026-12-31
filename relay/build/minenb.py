from json import dumps
def novabn(s):
 assert s.endswith('\n')
 return 'দেখাও('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'novabn':novabn}
labels={'novabn':['NOVA (Bangla)','raahulia/nova-lang']}
def register(reg):
 reg('novabn','python',['-B','/tools/minenb/run.py'],[('ধরি নাম = 6; দেখাও(নাম * 7);','42\n'),('ধরি বয়স = 17; print(বয়স + 1);','18\n'),(novabn('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/raahulia/nova-lang/tree/3d2421678ab6ca6479ccf543c90e0edd637c2d32')
