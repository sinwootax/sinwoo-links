# schedule.json 을 검사해서 index.html 과 _build/template.html 안의 일정 데이터에 넣는다.
# 사용: python3 _build/apply_schedule.py        (저장소 맨 위 폴더에서)
# 링크 목록(암호화된 부분)은 건드리지 않는다.
# f 값: y = 노란 바탕(1년에 한 번 하는 것, 부가세 신고기한, 간이지급명세서·지급명세서), n = 올해 개정
import json, re, sys, os, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def bad(m): sys.exit('중단: ' + m)
def day(s, w):
    try: return datetime.date.fromisoformat(s)
    except Exception: bad(w + ' 날짜가 잘못됨: ' + str(s))
J = json.load(open(os.path.join(R, 'schedule.json'), encoding='utf-8'))
if set(J) != {'checked', 'year', 'holidays', 'items', 'provide', 'log'}: bad('맨 위 항목 이름이 다름')
Y = J['year']; day(J['checked'], 'checked')
def text(v, w, n, empty=False):
    if not isinstance(v, str) or (not v and not empty) or len(v) > n or re.search(r'[<>\n]|https?:', v): bad(w + ' 글이 잘못됨: ' + repr(v)[:80])
for k, v in J['holidays'].items(): day(k, '공휴일'); text(v, '공휴일', 20)
if not 90 <= len(J['items']) <= 200: bad('일정 개수가 이상함: %d' % len(J['items']))
for x in J['items']:
    if not {'d', 'k', 's', 't', 'n', 'f'} <= set(x) <= {'d', 'k', 's', 't', 'n', 'f', 'fix'}: bad('일정 항목 이름이 다름: ' + str(x))
    if day(x['d'], '일정').year != Y: bad('연도가 다름: ' + x['d'])
    if 'fix' in x: day(x['fix'], 'fix')
    if x['k'] not in ('t', 'i') or not re.fullmatch('y?n?', x['f']): bad('k 또는 f 값: ' + str(x))
    text(x['s'], 's', 30); text(x['t'], 't', 80); text(x['n'], 'n', 160, True)
for x in J['provide']:
    if set(x) != {'d', 'g', 's', 'ok', 'src'} or not isinstance(x['ok'], bool): bad('자료 제공 항목: ' + str(x))
    day(x['d'], '자료 제공'); text(x['g'], 'g', 10); text(x['s'], 's', 30); text(x['src'], 'src', 120)
for x in J['log']:
    if set(x) != {'d', 'w'}: bad('log 항목: ' + str(x))
    day(x['d'], 'log'); text(x['w'], 'log', 160)
o = {'checked': J['checked'], 'year': Y, 'holidays': J['holidays'], 'items': J['items'], 'provide': [{k: x[k] for k in ('d', 'g', 's', 'ok')} for x in J['provide']], 'log': J['log'][-5:]}
js = '/*SCHEDULE*/' + json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '/*END-SCHEDULE*/'
for f in ('index.html', '_build/template.html'):
    p = os.path.join(R, f); s = open(p, encoding='utf-8').read()
    n, c = re.subn(r'/\*SCHEDULE\*/.*?/\*END-SCHEDULE\*/', lambda m: js, s, flags=re.S)
    if c != 1: bad(f + ' 안에서 일정 자리를 찾지 못함')
    open(p, 'w', encoding='utf-8').write(n)
print('완료: 일정 %d개, 자료 제공 %d개, 확인일 %s' % (len(J['items']), len(J['provide']), J['checked']))
