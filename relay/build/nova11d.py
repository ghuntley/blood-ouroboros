def source(s):
    assert s.endswith('\n') and '』' not in s and '\n' not in s[:-1]
    return '输出(『'+s[:-1]+'』)\n'
wrap={'xyspstf':source}
labels={'xyspstf':['XYScript','PSTF Chinese statement subset / Python WASI']}
reject=('输出(未知)','unknown variable')
def register(reg):
 reg('xyspstf','python',['-B','/tools/nova11d/main.py'],[
 ('令 计数器@整数 为 0\n当 计数器 小于 3 循环\n输出(“值” 加 转为铭文(计数器))\n计数器 为 计数器 加 1\n结束循环','值0\n值1\n值2\n'),
 ('令 分数 为 72\n若 分数 大于等于 80 则\n输出(“好”)\n否则若 分数 大于等于 60 则\n输出(“及格”)\n否则\n输出(“差”)\n结束','及格\n'),
 ('对于 数 在 范围(2, 5) 循环\n输出(数)\n结束循环','2\n3\n4\n'),
 (source('文字 "test"\n'),'文字 "test"\n')],'esolangs.org/w/index.php?title=XYScript&oldid=186816')
