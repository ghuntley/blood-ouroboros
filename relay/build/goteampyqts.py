def tahalang(s):
 assert s.endswith('\n') and not set(s[:-1]).intersection('"\\\n')
 return 'print("'+s[:-1]+'")\n'
def tinyhaji(s):
 assert s.endswith('\n') and s.isascii() and '~TH' not in s
 t=s[:-1]
 edits=[]
 for code,count in [(92,4096),(92,256),(92,16),(92,4),(92,1),(34,1),(39,1),(10,1),(13,1),(9,1)]:
  old=chr(code)*count
  if old not in t:continue
  mark='~TH'+str(len(edits))+'~'
  t=t.replace(old,mark)
  edits.append((mark,code,count))
 t="'"+t+"'"
 for mark,code,count in edits:
  t="replace("+t+",'"+mark+"',char("+str(code)+")*"+str(count)+")"
 return 'print('+t+')\n'
wrap={'tahalang':tahalang}
labels={'tahalang':['TahaLang','Tahapishnahad/TahaLang']}
def register(reg):
 reg('tahalang','python',['-B','/tools/goteampyqts/tahalang.py'],[('let n = 6\nprint(n * 7)','42\n'),('print("hi" + "there")','hithere\n'),(tahalang("a'b\n"),"a'b\n")],'github.com/Tahapishnahad/TahaLang')
