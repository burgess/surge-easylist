"""Emit exact HTTPS hostnames and corresponding CSS script patterns."""
from pathlib import Path
import re

# Avoid intercepting obvious static assets and media. Check MIME inside the script.
PAGE = r'(?i)^https?://(?![^?#]*\.(?:js|mjs|css|json|map|png|jpe?g|gif|webp|avif|svg|ico|woff2?|ttf|otf|wasm|pdf|zip|mp4|webm|m4s|m3u8|ts|mp3|m4a|aac)(?:[?#]|$))'

def render(template,hosts):
    hosts=sorted(set(hosts))
    if not hosts or not all(re.fullmatch(r'(?:[a-z0-9-]+\.)+[a-z]{2,63}',h) for h in hosts):
        raise ValueError("Invalid hosts")
    exclusions=['-<ip-address>','-<simple-hostname>']
    for h in sorted(set(Path('mitm-exclude.txt').read_text().split())):
        exclusions.extend(['-'+h, '-*.'+h])
    exclusions.extend('-*'+word+'*' for word in (
        'bank','pay','wallet','login','signin','passport','account','auth','mail',
        'finance','billing','health','hospital','insurance','credit','password','secure','gov.'))
    entries=exclusions+hosts+['{{{extra_mitm}}}']
    script=('EasyListCSS = type=http-response,pattern='+PAGE+
            ',requires-body=true,max-size=2097152,script-path=https://raw.githubusercontent.com/burgess/surge-easylist/main/cosmetic.js?v=5,script-update-interval=86400')
    # Static fallback uses only ad-specific markers, independent of script dispatch.
    core = ('.ad-item-ssp,.adspop,#adFloat,[data-ssp-slot-id],[data-ssp-float-slot],'
            '[data-ssp-popup],[data-legacy-ad-icons],[data-ad_slot_key],[data-event=ad_click],'
            '.article-ads-btn,ins.adsbygoogle,[data-ad-client][data-ad-slot]')
    # Match the actual HTML prologue, not a quoted closing tag in JS or JSON.
    head = r'(?is)\A(.{0,512}?<html\b[^>]*>\s*<head\b[^>]*>.*?)(</head\s*>)'
    rewrite = ('[Body Rewrite]\nhttp-response '+PAGE+' '+head+
               ' $1<style>'+core+'{display:none!important}</style>$2\n')
    # Some clients process native rewrites without running the remote script.
    # Limit the fallback to non-live DPlayer JSON with a main video and pre-roll array.
    start = (r'(<div\b(?=[^<>]*?\sclass=\x22[^\x22]*\bdplayer\b)[^<>]*?\sdata-config=\x27'
             r'\{\x22live\x22:false,(?=[^\x27<>]*\x22video\x22:\{)(?=[^\x27<>]*\x22pre_ads\x22:\[)'
             r'(?:[^\x27<>]*?,)?\x22)')
    for key in ('ssp_ads','post_ads','pause_ads','pre_ads'):
        rewrite += ('http-response '+PAGE+' '+start+key+r'(?=\x22:)'+' $1el_disabled_'+key+'\n')
    return template.rstrip()+'\n\n[MITM]\nhostname = %APPEND% '+', '.join(entries)+'\n\n[Script]\n'+script+'\n\n'+rewrite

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
