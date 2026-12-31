import json
def abrvalg(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
def cfpl(s):
 assert s.endswith('\n')
 t=''.join('['+c+']' if c in '[]"#' else '#' if c=='\n' else c for c in s[:-1])
 return 'VAR x AS INT\n START\n OUTPUT: "'+t+'"\n STOP\n'
wrap={'abrvalg':abrvalg,'cfpl':cfpl}
labels={'abrvalg':['Abrvalg','akrylysov/abrvalg'],'cfpl':['CFPL','louisalbertapas/cfpl-interpreter']}
def register(reg):
 reg('abrvalg','python',['-B','/tools/minewave/ab.py'],[('func square(n):\n    n*n\nprint(square(7))\n','49\n'),('print(6*7)\n','42\n'),(abrvalg('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/akrylysov/abrvalg/tree/098fe45653b87e72609bd1bc1b06a1957822f905')
 reg('cfpl','python',['-B','/tools/minewave/cf.py'],[('VAR x=6*7 AS INT\n START\n OUTPUT: x\n STOP\n','42\n'),('VAR n AS INT\n START\n n = 9\n OUTPUT: "n=" & n\n STOP\n','n=9\n'),(cfpl('a"b\\c\nd#e\n'),'a"b\\c\nd#e\n')],'github.com/louisalbertapas/cfpl-interpreter/tree/891483e0144eb3b598370bd6ef23b115ce302467')
