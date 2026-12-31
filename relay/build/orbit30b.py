import json
def main(body):
 return 'HORA DO SHOW\n'+body+'\nBORA CUMPADE 0;\nBIRL\n'
def encode(s):
 return main('CE QUER VER ESSA PORRA? ('+json.dumps(s.replace('%','%%'),ensure_ascii=False)+');')
wrap={'birl':encode}
labels={'birl':['BIRL','BIRL integer control flow and formatted output / CPython WASI']}
def cond(x):
 return main('MONSTRO X = %d;\n'%x+'''ELE QUE A GENTE QUER? (X > 2)
CE QUER VER ESSA PORRA? ("big %d", X);
NAO VAI DAR NAO
CE QUER VER ESSA PORRA? ("small");
BIRL''')
controls=[(main('MONSTRO A = 7, B = 4, RES; RES = A + B * 3; CE QUER VER ESSA PORRA? ("result %d\\n", RES);'),'result 19\n'),(cond(5),'big 5'),(cond(1),'small'),(encode('%d "X"\\\n'),'%d "X"\\\n')]
def register(reg):
 reg('birl','python',['-B','/tools/orbit30b.py'],controls,'https://birl-language.github.io/')
