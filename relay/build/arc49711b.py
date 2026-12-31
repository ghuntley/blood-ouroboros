def source(s):
    return 'X=["'+s.replace('"','""')+'"]\n&X\n!'
wrap={'tf11':source}
labels={'tf11':['T F','State declarations, assignments, conditional skips and labels / Python WASI']}
reject=('&U', 'unknown state')
def register(reg):
    reg('tf11','python',['-B','/tools/arc49711b/main.py'],[('A=[T]\nB=[F]\nA$B\n&A\n!', 'F'), ('A=[T]\nB=[F]\nA=T\n&B\n&A', 'T'), ('A=[T]\nB=[F]\nC=[B,A]\nY>\n&A\n<Y\n&C', 'FT')],'esolangs.org/w/index.php?title=T_F&oldid=180777')
