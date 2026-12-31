def losst52(s):
 assert '\n' not in s and ' :--:' not in s
 return '--:'+s+' :--:sink :$\n'
wrap={'losst52':losst52}
labels={'losst52':["Loss't",'Ordered graph rewrites and marked-line output / CPython WASI']}
controls=[('--:a :--:b :--:c :$','ab'),('--:a :--:b :\n--:x :--:y :$','x'),('--:aa :--:bb :$\n--:cc :--:dd :$','aacc'),('--:A :--:B :\n--:D :--:C :\n--:x :--:Y :$','x')]
negative='--:x :'
def register(reg):reg('losst52','python',['-B','/tools/spr52052c/run.py'],controls,'esolangs.org/wiki/Loss%27t')
