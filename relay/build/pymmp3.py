import json
def nexlang(s):
 assert s.endswith('\n')
 return '[>= '+json.dumps(s[:-1],ensure_ascii=False)+']\n'
wrap={'nexlang':nexlang}
labels={'nexlang':['NEX','aomdsband1-cmd/NEX-Programming-Language']}
def register(reg):
 reg('nexlang','python',['-B','/tools/pymmp3/nrun.py'],[('x = 6\n[>= x * 7]','42\n'),('nums = [1, 2, 3]\n[>= nums[1] + nums[2]]','5\n'),('[>= "hi"]','hi\n')],'github.com/aomdsband1-cmd/NEX-Programming-Language')
