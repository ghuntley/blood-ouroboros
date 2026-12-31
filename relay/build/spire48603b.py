def encode(s):
    assert s.endswith('\n') and all('"' not in t or "'" not in t for t in s.split('\n'))
    def quote(t):
        c="'" if '"' in t else '"'
        return c+t+c
    return ''.join("WRITE() "+quote(t)+"\n" for t in s[:-1].split('\n'))
wrap={'hicest':encode}
labels={'hicest':['HicEst','Independent HicEst DO, numeric and text evaluator / CPython WASI']}
def register(reg):
 reg('hicest','python',['-B','/tools/spire48603b/main.py'],[
 ('DO i = 1, 5\nWRITE() i^2\nENDDO','1\n4\n9\n16\n25\n'),
 ('CHARACTER msg = "left"\nWRITE() msg // " right"','left right\n'),
 ('a=5; b=-4; WRITE() INT(A/B), MOD(a,b)','-1 1\n'),
 ('DO i=1,3\nDO j=1,i\nWRITE(APPend) "*"\nENDDO\nWRITE() " "\nENDDO','* \n** \n*** \n')],'rosettacode.org/wiki/Category:HicEst')
