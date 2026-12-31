def emit(s):
 assert s.endswith('\n')
 return ''.join('言 '+x+'\n' for x in s[:-1].split('\n'))
controls=[('有物名.X\n.X者，六也\n.X者，乘.X以七也\n子曰：.X','42\n'),('吾将往_L\n言 fail\n有地名曰_L\n言 ok','ok\n'),('有物名.Y\n.Y者，余十以三也\n子曰：.Y'.replace('十','10'),'1\n')]
negative='子曰：.Z'
labels={'xiyou14':['隰有苌楚','Independent subset interpreter / CPython WASI']}
wrap={'xiyou14':emit}
def register(reg):reg('xiyou14','python',['-B','/tools/arc49714d/main.py'],controls,'esolangs.org/w/index.php?title=%E9%9A%B0%E6%9C%89%E8%8B%8C%E6%A5%9A&oldid=171211')
