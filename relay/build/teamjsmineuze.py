import json
def whatlang(s):
 return json.dumps(s,ensure_ascii=False)+'.\n'
wrap={'whatlang':whatlang}
labels={'whatlang':['WhatLang (2024)','whatlang-interpreter / QuickJS']}
def register(reg):
 reg('whatlang','qjs',['--std','--script','/tools/teamjsmineuze-whatlang.js'],[('6 7*.','42'),('9answer=_answer^2+.','11')],'github.com/DGCK81LNN/whatlang-interpreter/tree/21be3148c6004f9bff4672736191a16d0301f78a')
