from json import dumps
def infinitelang(s):
 assert s.endswith('\n')
 return 'say('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'infinitelang':infinitelang}
labels={'infinitelang':['Infinite Language','Shreyasranveer08/infinite-lang']}
def register(reg):
 reg('infinitelang','python',['-B','/tools/pyill/run.py'],[('repeat 2:\n    say(6*7)\n','42\n42\n'),(infinitelang('a"b\nc\n'),'a"b\nc\n')],'github.com/Shreyasranveer08/infinite-lang')
