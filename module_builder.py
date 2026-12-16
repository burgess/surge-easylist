"""Emit exact HTTPS hostnames and corresponding CSS script patterns."""
from pathlib import Path
import re

def chunks(hosts,limit=1800):
    values = []
    for host in sorted(hosts):
        if not re.fullmatch(r'(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}', host):
            raise ValueError(host)
        fragment=host.replace('.',r'\.')
        if sum(map(len, values))+len(values)+len(fragment)>limit:
            yield '|'.join(values)
            values=[]
        values.append(fragment)
    if values:
        yield '|'.join(values)

def render(template,hosts):
    hosts=sorted(set(hosts))
    if not hosts:
        raise ValueError("No matching hosts")
    scripts=[]
    for index,group in enumerate(chunks(hosts)):
        pattern='^https?://(?:'+group+')(?::[0-9]+)?/'
        re.compile(pattern)
        scripts.append('EasyListCSS%03d = type=http-response,pattern=%s,requires-body=true,max-size=2097152,script-path=https://raw.githubusercontent.com/burgess/surge-easylist/main/cosmetic.js,script-update-interval=86400' % (index,pattern))
    return template.rstrip()+'\n\n[MITM]\nhostname = %APPEND% '+', '.join(hosts)+'\n\n[Script]\n'+'\n'.join(scripts)+'\n'

SENSITIVE = re.compile(
    r"banc|bolsa|borsa|med\.|\.med|bourse|dinheiro|santander|job|kariyer|sante|pharm|finan|diabet|dating|adult|sex|porn|xxx|hentai|xnxx|xvideo|onlyfans|erotic|bet365|gambli|gouv|savings|versicher|medikal|saude|salud|kranken|recht|lawyer|legal|justice|court|judicial|lawfirm|revenue|pajak|sehat|saglik|mutual|securit|trader|foreks|banka|"
    r'bank|credit|debit|card|pay|wallet|financ|fintech|money|fund|invest|broker|stock|forex|'
    r'crypto|bitcoin|coin|trade|trading|tax|insurance|loan|cash|deposit|pension|mortgage|'
    r'login|passport|signin|sign-in|account|auth|password|identity|secure|vault|captcha|'
    r'mail|inbox|outlook|webchat|messenger|webdisk|cloud|drive|dropbox|github|gitlab|'
    r'health|medic|hospital|clinic|doctor|patient|pharma|mental|cancer|therapy|'
    r'shop|store|market|checkout|order|booking|ticket|casino|betting|credit|security|'
    r'(^|\.)(gov[a-z]?|gob|gouv|go|mil|edu|ac|nhs|police|army|post|admin|vpn|api|'
    r'sso|id|my|private|docs|app|chat|office|portal|support|member|members|billing|'
    r'google|yahoo|microsoft|amazon|apple|ebay|alibaba|yandex|baidu|sina|sohu|163|126|'
    r'qq|weixin|wechat|facebook|instagram|twitter|telegram|tiktok|linkedin|whatsapp|'
    r'taobao|jd|tmall|aliexpress|zendesk|openai|chatgpt|githubusercontent|live|msn|bing|'
    r'vk|proton|stripe|reddit|discord|zoom|naver|kakao|tencent|huawei|mi|samsung|'
    r'citibank|hsbc|chase|visa|swift|amex|dhl|ups|fedex|usps|wellsfargo|fidelity|'
    r'weibo|douyin|xiaomi|line|slack|notion|x|icloud|adobe|oracle|salesforce)(\.|$)')
def selected(css,paths,blocked,psl,excluded):
    result=set()
    for h,p in paths:
        rule=css.get(h,{})
        if not rule.get('hide') or 'elemhide' in rule.get('skip',[]):
            continue
        if SENSITIVE.search(h) or h.startswith('xn--') or '.xn--' in h:
            continue
        if h in psl or '*.'+h.split('.',1)[1] in psl:
            continue
        parts=h.split('.')
        if any('.'.join(parts[i:]) in blocked or '.'.join(parts[i:]) in excluded for i in range(len(parts))):
            continue
        result.add(h)
    return result

def write_module(css,paths,blocked,psl):
    hosts=selected(css,paths,blocked,psl,set(Path('mitm-exclude.txt').read_text().split()))
    path=Path('EasyList.sgmodule')
    old=path.read_text() if path.exists() else ''
    if 'hostname = %APPEND% ' in old:
        previous=set(old.split('hostname = %APPEND% ')[1].splitlines()[0].split(', '))
        if len(hosts-previous)>max(50, len(previous)//20):
            raise ValueError("Large MITM expansion requires review")
    print('MITM exact hosts',len(hosts))
    path.write_text(render(Path('module.template').read_text(),hosts))
