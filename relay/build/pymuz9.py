def pyvlang(s):
 assert '"' not in s
 lines=s.split('\n')
 assert len(lines)<64
 for t in lines:
  words=t.split()
  assert len(words)<100 and ' '.join(words)==t and (not words or words[-1] not in words[:-1])
 return ''.join('writeLine "'+t+'"\n' for t in lines[:-1])+('write "'+lines[-1]+'"\n' if lines[-1] else '')
def senegal(s):
 import cmorg
 return cmorg.senegal(s).replace("'",r"\x27").replace(r'\"',r'\x22').replace('"',"'").replace(' ',r'\x20').replace('\t',r'\x09')
wrap={'pyvlang':pyvlang}
labels={'pyvlang':['VLang (Vvamp)','Vvamp/VLang']}
def register(reg):
 reg('pyvlang','python',['-B','/tools/pymuz9/vinterpret.py'],[('int total = 6\ntotal += 36\nwriteLine total\n','42\n'),('write "hello"\nwriteLine "!"\n','hello!\n'),(pyvlang('A\nB\n'),'A\nB\n')],'github.com/Vvamp/VLang')
def gua(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and 'ZZY' not in s
 t=s[:-1].replace(chr(96),'ZZYT').replace('"','ZZYQ').replace(' ','ZZYS')
 return 'std := _G s := std::string t := s::gsub(`'+t+'`,`ZZYT`,s::char(96)) t = s::gsub(t,`ZZYQ`,s::char(34)) t = s::gsub(t,`ZZYS`,s::char(32)) std::print(t)\n'
