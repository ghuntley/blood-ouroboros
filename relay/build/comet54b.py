import re
def encode(s):
 assert s.isascii()
 parts=['list']
 for seg in re.split('(["\n\r\t])',s):
  if not seg:continue
  parts.append('print text '+('list '+str(ord(seg))+' all' if seg in ('"','\n','\r','\t') else '"'+seg+'"'))
 return ' '.join(parts)+' all \n'
wrap={'sletone':encode}
labels={'sletone':['SLet 1','Independent set arithmetic and list evaluator / CPython WASI']}
t='hello  "world"\\\nend'
controls=[('list let a combine 1 4 all let b combine 5 6 all print number size lv 0 a b all','4'),('list print text list lv 0 60 5 lv 1 6 11 all all','AB'),('list let a list 12 17 all print number index 1 of a all','17'),(encode(t),t)]
negative='list print number lv 1 2'
def register(reg):
 reg('sletone','python',['-B','/tools/comet54b/sletone.py'],controls,'esolangs.org/w/index.php?title=SLet_1&oldid=173731')
