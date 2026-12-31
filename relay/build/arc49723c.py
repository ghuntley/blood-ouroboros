import json
def encode(s):return '鬕麤纙攩龘閬 '+json.dumps(s)+' 纗龘\n'
controls=[('龘龘麤懿曦 A, B, C 蠹龘 Integer\n龘齉爨靐麤 A 龘麤齉亹 7\n龘齉爨靐麤 B 龘麤齉亹 5\n麤靈鬱龘鬱齉麤 C 鵀麤䘔衉閬 A B\n鬕麤纙攩龘閬 C 纗龘','12'),('龘龘麤懿曦 X 蠹龘 Integer 攮龘 9\n䨻龘爨麤䨻錷齆 X 4\n鬕麤纙攩龘閬 X 纗龘','5'),('龘龘麤懿曦 N 蠹龘 Integer 攮龘 0\n騲龘騲懿麤 N\n鬕麤纙攩龘閬 "skip" 纗龘\n鬕麤纙攩龘閬 "ok" 纗龘','ok'),(encode('a"b\n'),'a"b\n')]
bad='鬕麤纙攩龘閬 X 纗龘'
# registered
wrap={'ydkqsxhw':encode}
labels={'ydkqsxhw':['一丁丂七丄丅丆万丈三上下丌不与丏丐丑丒专且丕世丗丘丙业丛东丝丞丟丠両丢丣两严並丧丨丩个丫丬中丮丯丰丱串丳临丵丶丷丸丹为主丼丽举丿乀乁乂乃乄久乆乇么义乊之乌乍乎乏','Chinese keyword language, integer arithmetic, assignment and conditional execution subset / CPython WASI']}
def register(reg):reg('ydkqsxhw',"python",["-B","/tools/arc49723c.py"],controls,'esolangs.org/w/index.php?title=%E4%B8%80%E4%B8%81%E4%B8%82%E4%B8%83%E4%B8%84%E4%B8%85%E4%B8%86%E4%B8%87%E4%B8%88%E4%B8%89%E4%B8%8A%E4%B8%8B%E4%B8%8C%E4%B8%8D%E4%B8%8E%E4%B8%8F%E4%B8%90%E4%B8%91%E4%B8%92%E4%B8%93%E4%B8%94%E4%B8%95%E4%B8%96%E4%B8%97%E4%B8%98%E4%B8%99%E4%B8%9A%E4%B8%9B%E4%B8%9C%E4%B8%9D%E4%B8%9E%E4%B8%9F%E4%B8%A0%E4%B8%A1%E4%B8%A2%E4%B8%A3%E4%B8%A4%E4%B8%A5%E4%B8%A6%E4%B8%A7%E4%B8%A8%E4%B8%A9%E4%B8%AA%E4%B8%AB%E4%B8%AC%E4%B8%AD%E4%B8%AE%E4%B8%AF%E4%B8%B0%E4%B8%B1%E4%B8%B2%E4%B8%B3%E4%B8%B4%E4%B8%B5%E4%B8%B6%E4%B8%B7%E4%B8%B8%E4%B8%B9%E4%B8%BA%E4%B8%BB%E4%B8%BC%E4%B8%BD%E4%B8%BE%E4%B8%BF%E4%B9%80%E4%B9%81%E4%B9%82%E4%B9%83%E4%B9%84%E4%B9%85%E4%B9%86%E4%B9%87%E4%B9%88%E4%B9%89%E4%B9%8A%E4%B9%8B%E4%B9%8C%E4%B9%8D%E4%B9%8E%E4%B9%8F&oldid=176549')
