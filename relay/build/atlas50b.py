import re
def batch(s):
 assert s.isascii()
 return '@echo off\nechos '+re.sub(r'[^a-zA-Z0-9_.,:-]',lambda m:'%@char['+str(ord(m[0]))+']',s)+'\n'
wrap={'batch4dos':batch}
labels={'batch4dos':['4DOS Batch','Local 4DOS Batch subset / CPython WASI']}
controls=[('@echo off\nset word=ha\ndo 3\nechos %word%\nenddo\necho.','hahaha\n'),('echo %@repeat[*,5]','*****\n'),('echos %@left[2,ABC]\necho %@right[1,DEF]','ABF\n'),(batch('hi[]%\nx'),'hi[]%\nx')]
def register(reg):reg('batch4dos','python',['-B','/tools/atlas50b/batch.py'],controls,'rosettacode.org/wiki/Category:4DOS_Batch')
