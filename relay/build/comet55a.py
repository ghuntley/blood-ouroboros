def cjk(s):
 return '推『'+s.replace('＼','＼＼').replace('『','＼『').replace('』','＼』')+'』出丢'
wrap={'cjkgolfer':cjk}
labels={'cjkgolfer':['CJKGolfer','Original stack, arithmetic and control subset / WASI Python']}
def register(reg):
 reg('cjkgolfer','python',['-B','/tools/comet55a/run.py'],[
 ('推六扔出丢乘七出丢','426'),
 ('推二推三跨二出丢出丢出丢','232'),
 ('若假则出『wrong』否出一加二止','3'),
 ('推三若求作出求推丢减一止毁','321'),
 (cjk('＼『x』\ny'),'＼『x』\ny')],'esolangs.org/wiki/CJKGolfer')
