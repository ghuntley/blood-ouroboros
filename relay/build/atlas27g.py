import json
def encode(s):
 return 'set(0,'+json.dumps(s,ensure_ascii=False)+');print(0);\n'
wrap={'flinnscrip':encode}
labels={'flinnscrip':['FlinnScrip','Local FlinnScrip stack and variable subset / CPython WASI']}
controls=[
 ('set(0,6);set(1,7);multiply(0,var(1));print(0);','42'),
 ('set(0,3);while(0>0){print(0);add(0,-1);};','321'),
 ('push(4);push(6,stack.bottom);add(stack.top,stack.bottom);reverse;print(stack.top);print(stack.bottom);','610'),
 ('set(0,65);string(0);append(0,"B");if(0="AB"){print(0);};','AB'),
 (encode('X\\Y\n"ok"'),'X\\Y\n"ok"')]
def register(reg):
 reg('flinnscrip','python',['-B','/tools/atlas27g.py'],controls,'esolangs.org/wiki/FlinnScrip')
