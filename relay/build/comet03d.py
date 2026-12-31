def qiankun(s):
    esc={34:'\\"',92:'\\\\',10:'\\n',13:'\\r',9:'\\t',0:'\\0'}
    return '开始 "'+s.translate(esc)+'" 入乾 写 结束\n'
labels={'qiankun':['乾坤','Independent dual stack 乾坤 interpreter / CPython WASI']}
wrap={'qiankun':qiankun}
def register(reg):
    reg('qiankun','python',['-B','/tools/comet03d/qiankun.py'],[
        ('定义 阶乘 复乾 1 入乾 大于 若 复乾 1 入乾 减 阶乘 乘 否则 弃乾 1 入乾 结束若 结束定义 开始 5 入乾 阶乘 写行 结束','120\n'),
        ('开始 6 入坤 7 入乾 坤入乾 乘 写 结束','42'),
        ('开始 3 入乾 循环 复乾 写 1 入乾 减 复乾 非 跳出若 再循环 结束','321'),
        ("开始 'A' 入乾 1 入乾 加 写字符 结束",'B'),
        (qiankun('a"\n\\坤 # '),'a"\n\\坤 # ')],'esolangs.org/w/index.php?title=%E4%B9%BE%E5%9D%A4&oldid=186090')
