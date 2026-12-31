import json,re
def micro(s):
 assert s.endswith('\n')
 # BiwaScheme 0.8.3 decodes hex escapes before paired backslashes.
 text=json.dumps(s[:-1],ensure_ascii=False)
 text=re.sub(r'(?<=\\)[xX](?=[0-9a-fA-F]+;)',lambda m:chr(92)+'x'+format(ord(m[0]),'x')+';',text)
 return '(call/fresh (lambda (q) (== q '+text+')))\n'
wrap={'microkanren':micro}
labels={'microkanren':['μKanren','Hemann and Friedman / BiwaScheme']}
def register(reg):
 reg('microkanren','qjs',['--std','--script','/tools/schemeteam/microkanren.js'],[
  ('(call/fresh (lambda (q) (disj (== q 5) (== q 6))))','5\n6\n'),
  ("(call/fresh (lambda (q) (call/fresh (lambda (x) (conj (== (cons q x) '(42 . 7)) (== x 7))))))",'42\n'),
  ("(call/fresh (lambda (q) (conj (== q 1) (== q 2))))",'')],
  'github.com/jasonhemann/microKanren/tree/0f4505db0d2525fc3d567c5183e45f28992cfe72')
