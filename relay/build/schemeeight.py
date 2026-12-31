import json
def regexpl(s):
 return 'def Main()\n    ! '+json.dumps(s,ensure_ascii=False)+'\n'
wrap={'regexpl':regexpl}
labels={'regexpl':['RegexPL','Local Scheme / QuickJS regex']}
def register(reg):
 reg('regexpl','qjs',['--std','--script','/tools/schemeeight/regexpl.js'],[
  ('def Main()\n    ! "Hello world"\n','Hello world'),
  ('def Main()\n    ! f("g32b5")\ndef f(x)\n    x /^[^0-9]*([0-9]+)(.*)$/\n        ! x[1] "-" f(x[2])\n    ! ""\n','32-5-'),
  ('def Main()\n    ! t("x","y") t("x","n") t("n","y")\ndef t(a,b)\n    a /^x$/\n        b /^y$/\n            ! "yes"\n        ! "maybe"\n    ! "no"\n','yesmaybeno')],
  'esolangs.org/wiki/RegexPL')
