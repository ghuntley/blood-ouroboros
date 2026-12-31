def sixa(s):
    return '@' + '"'+s.replace('"','''"&'"'"''')+'"&\n'
wrap={'sixa':sixa}
labels={'sixa':['6A','Original 6A subset / Python WASI']}
def register(reg):
    reg('sixa','python',['-B','/tools/worldlane22.py'],[('@$jjj///)&','15'),('@/j{\'bad\'\'skip\'"ok"&&','okok'),('@\'hi\'"x"&','hix'),(sixa('a"b\nc'),'a"b\nc')],'esolangs.org/wiki/6A')
