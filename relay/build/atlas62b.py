def main(body):
 return 'void(string s) bprint = #23;\nstring(float x) ftos = #26;\nfloat(vector v) vlen = #12;\nvoid() main = {\n'+body+'\n};\n'
def quakec(s):
 assert '\r' not in s
 q=s.replace('\\','\\\\').replace('"',r'\"').replace('\n',r'\n').replace('\t',r'\t')
 return main('local string msg; msg = "'+q+'"; bprint(msg);')
wrap={'quakec':quakec}
labels={'quakec':['QuakeC','Original headless QuakeC subset / WASI Python']}
def register(reg):
 reg('quakec','python',['-B','/tools/atlas62b/qc.py'],[
 (main("local vector v; v = '3 4 0'; bprint(ftos(vlen(v)));"),'5'),
 (main("local vector v; v = '2 3 4' * 3; bprint(ftos(v * '1 0 3'));"),'42'),
 (main('local float n; n = 1; while(n < 12){ n = n * 2; } if(n == 16){ bprint(ftos(n)); }'),'16'),
 (quakec('a"b\\C\n'),'a"b\\C\n')],'quake.zone/docs/quakec.pdf')
