import json
def rhot52(s):return ':x/%'+json.dumps(s).replace(' ',r'\u0020')
wrap={'rhot52':rhot52}
labels={'rhot52':['Rhotor','Unary functions, nil, pattern matching and string-list tails / CPython WASI']}
controls=[(':x/%"hi"','hi'),(':x/<<<:a,:b>/b>.%"ABCDE">','BCDE'),(':x/<<<:a,:b>/<a,b>>.%"XY">','XY'),(':x/<<>/%"yes">.<>','yes')]
negative=':x/%"open'
def register(reg):reg('rhot52','python',['-B','/tools/spr52052g/run.py'],controls,'esolangs.org/wiki/Rhotor')
