def sichuan(s):
 assert s.endswith('\n') and '’' not in s
 return '开腔（‘'+s[:-1]+'’）\n'
wrap={'sichuan':sichuan}
labels={'sichuan':['SichuanLang','AoiKuiyuyou/SichuanLang']}
def register(reg):
 reg('sichuan','python',['-B','/tools/pyqt2416g/sichuan.py'],[('开腔（四十二）','42\n'),('甲搁17\n开腔（甲）','17\n'),(sichuan('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/AoiKuiyuyou/SichuanLang')
