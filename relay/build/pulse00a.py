def emit(s):
 assert s.count('"')<90 and '\r' not in s
 return '"'+s.replace('"','" ++ q ++ "')+'" . q = $$deserialize ~~16\'730222\n'
wrap={'scrapscript':emit}
labels={'scrapscript':['Scrapscript','tekknolagi/scrapscript Python evaluator / CPython WASI']}
bad=[b'1 +',b'"abc',b'x + 3']
def register(reg):
 reg('scrapscript','python',['-B','/tools/pulse00a/scrap.py'],[
 ('(x -> x * x) 7','49\n'),
 ('quicksort [4, 1, 2]','[1, 2, 4]\n'),
 ('(x -> "hi" ++ x) "!"','hi!'),
 ('{n=42} @ n','42\n'),
 (emit('x"y\\z\n'),'x"y\\z\n')],'github.com/tekknolagi/scrapscript')
