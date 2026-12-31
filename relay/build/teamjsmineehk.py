def program(src):
 return 'ΠΡΟΓΡΑΜΜΑ demo\nΑΡΧΗ\n'+src+'\nΤΕΛΟΣ_ΠΡΟΓΡΑΜΜΑΤΟΣ\n'
def say(s):
 assert s.endswith('\n')
 lines=[]
 for t in s[:-1].split('\n'):
  q="'" if "'" not in t else '"'
  assert q not in t
  lines.append('ΓΡΑΨΕ '+q+t+q)
 return program('\n'.join(lines))
wrap={'glossa':say}
labels={'glossa':['ΓΛΩΣΣΑ (Glossa)','markoutso/glo / QuickJS']}
tests=[(program('ΓΡΑΨΕ 6 * 7'),'42\n'),(program('ΑΝ 7 > 4 ΤΟΤΕ\nΓΡΑΨΕ "yes"\nΑΛΛΙΩΣ\nΓΡΑΨΕ "no"\nΤΕΛΟΣ_ΑΝ'),'yes\n')]
def register(reg):
 reg('glossa','qjs',['--std','--script','/tools/teamjsmineehk-glossa.js'],tests,'github.com/markoutso/glo/tree/25982e56a095f591275cb0c670b8492934b63ac1')

def kolom(s):
 assert s.endswith('\n') and '\r' not in s and 'KLM_END' not in s and 'KLM_QUOTE' not in s
 return "লেখো <<'KLM_END'.gsub('KLM_QUOTE',39.chr)\n"+s.replace("'","KLM_QUOTE")+"KLM_END\n"
