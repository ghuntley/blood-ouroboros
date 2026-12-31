import json
def xiao52(s):return '乒乓 '+json.dumps(s)+'\n'
wrap={'xiao52':xiao52}
labels={'xiao52':['哮','Original variable, numeric and jump subset / CPython WASI']}
controls=[('哮 a\n咕\n吱\n吱\n喵\n吼 a','3'),('哮 a\n咕\n哮 b\n嗡 a b\n啊 b a\n呼 a b\n吼 a\n吼 b','21'),('哮 x\n嘭 4\n咕\n吼 x','0'),(xiao52('hi "a"\n'),'hi "a"\n')]
negative='吼 x'
def register(reg):reg('xiao52','python',['-B','/tools/arc49752a/run.py'],controls,'esolangs.org/wiki/%E5%93%AE')
