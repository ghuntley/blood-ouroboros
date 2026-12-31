def say(s):
 assert s.endswith('\n') and not any(c in s for c in ['"','#','\r'])
 return ''.join('FLEX "'+line+'"\n' for line in s[:-1].split('\n'))
wrap={'gymlang':say}
labels={'gymlang':['GymLang','thisismayank/gym_lang / QuickJS']}
tests=[('CREATINE 6 7','42\n'),('REPS 1 2 3 4','10\n')]
def register(reg):
 reg('gymlang','qjs',['--std','--script','/tools/teamjsmineehc-gymlang.js'],tests,'github.com/thisismayank/gym_lang/tree/be2e31c5372b5d0291460312146d156d153a823e')
def kuroko(s):
 import json
 assert s.endswith('\n')
 body=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\x22').replace("'",r'\x27').replace('#',r'\x23')
 return "let text = '"+body+"'\nprint(text)\n"
