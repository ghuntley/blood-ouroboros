def yaoyan(s):
 assert s.endswith('\n') and '」' not in s
 return '言 「'+s[:-1]+'」 。\n'
wrap={'yaoyan':yaoyan}
labels={'yaoyan':['Yaoyan','zandermode/yaoyan']}
def register(reg):
 reg('yaoyan','teamrustuzyao',[],[('言 以 六 乘 七 问 转文 。','四十二\n'),('定 名字 为 「爻言」 。\n言 「你好 」 加 名字 。','你好 爻言\n'),('言 「第一行\n第二行」 。','第一行\n第二行\n')],'github.com/zandermode/yaoyan')
