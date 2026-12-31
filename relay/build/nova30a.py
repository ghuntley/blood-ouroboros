import re
def nosubject(s):
    return 'makes A\nis A\n'+''.join(('becomes %d\ntalks\n'%ord(t) if t in '"\r\n' else 'says "'+t+'"\n') for t in re.findall(r'["\r\n]|[^"\r\n]+',s))+'stops\n'
wrap={'nosubject':nosubject}
labels={'nosubject':['NoSubject','Accumulator reference interpreter / CPython WASI']}
tests=[
 ('makes X\nis X\nbecomes 21\nadds by X\nspeaks\n','42'),
 ('makes X\nis X\nbecomes 3\nmakes Y\nis Y\nbecomes -1\nis X\nspeaks\nadds by Y\njumps to 7 using X','321'),
 ('makes A\nis A\nbecomes -65\nnegates itself\ntalks\nmakes B\nis B\nbecomes A\nspeaks','A65'),
 ('makes A\nis A\nbecomes 5\njumps to A\nspeaks\nsays "end"','end'),
 ('jumps to 3','fuck'),('makes X\nis X\ndisappears\ndisappears','fuck'),
 (nosubject('Hello, "NoSubject"!\n'),'Hello, "NoSubject"!\n')]
def register(reg):
 reg('nosubject','python',['-B','/tools/nova30a/nosubject.py'],tests,'esolangs.org/w/index.php?title=NoSubject&oldid=125930')
