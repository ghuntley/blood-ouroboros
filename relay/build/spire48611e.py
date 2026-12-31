def source(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return '言 "'+s[:-1]+'";\n'
wrap={'yanpstf':source}
labels={'yanpstf':['衍','Right-associative expressions, arrays and reductions / Python WASI']}
reject=('言 x;','undefined variable')
def register(reg):
    reg('yanpstf','python',['-B','/tools/spire48611e/main.py'],[
      ('x 是 10 减 3 减 2; 言 x;','9\n'),
      ('a 是 [1,2,3]; 言 折 加 a; 言 累 乘 a;','6\n[1, 2, 6]\n'),
      ('言 转 [[1,2],[3,4]];','[[1, 3], [2, 4]]\n')],'esolangs.org/w/index.php?title=%E8%A1%8D&oldid=184871')
