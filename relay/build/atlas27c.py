import json
def app(body):return 'using Toybox.System;\nfunction main() { '+body+' }\n'
def encode(s):
    return app('System.print('+json.dumps(s,ensure_ascii=False)+');')
wrap={'garminmc':encode}
labels={'garminmc':['Monkey C','Local Monkey C console subset / CPython WASI']}
controls=[
 (app('var scores = {:win => 7, :lose => 0}; if (scores.hasKey(:win)) { System.println(scores[:win] * 6); }'),'42\n'),
 (app('var values = [1,2,3]; values.add(4); var i = 0; var sum = 0; while (i < values.size()) { sum = sum + values[i]; i = i + 1; } System.print(sum);'),'10'),
 (app('var d = {}; d["red"] = "A"; d["blue"] = "B"; System.print(d["blue"]); System.println(d.size());'),'B2\n'),
 (encode('A"b\\c\n'),'A"b\\c\n')]
def register(reg):
 reg('garminmc','python',['-B','/tools/atlas27c.py'],controls,'developer.garmin.com/connect-iq/monkey-c/')
