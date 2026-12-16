"""Compile plain cosmetic selectors as data only, never executable filter code."""
import json,re
from pathlib import Path
SITE = re.compile(r'(?:[a-z0-9-]+\.)+[a-z]{2,63}')
# Simple selectors plus descendant and sibling combinators. No pseudo-code, escapes or CSS declarations.
TOKEN = r"""(?:[.#][\w-]+|\[[\w-]+(?:[~|^$*]?=(?:"[\w .:/?=&%-]*"|'[\w .:/?=&%-]*'|[\w-]+))?\])"""
SELECTOR = re.compile(r'(?:[a-zA-Z][\w-]*)?'+TOKEN+r'(?:'+TOKEN+r'|[ >+~]+(?:[a-zA-Z][\w-]*)?(?=[.#\[])|[ >+~]+[a-zA-Z][\w-]*)*',re.ASCII)

def compile_css(lists):
    rules = {}
    def put(host,key,value):
        rules.setdefault(host,{}).setdefault(key,set()).add(value)
    for lines in lists.values():
        for line in lines:
            if line.startswith('@@||') and '$' in line:
                host,_,opts=line[4:].partition('$')
                host=host.rstrip('^/')
                if SITE.fullmatch(host):
                    for opt in opts.split(','):
                        if opt in ('elemhide','generichide'):
                            put(host,'skip',opt)
            if line.startswith('!'):
                continue
            sep = '#@#' if '#@#' in line else '##'
            if sep not in line:
                continue
            scope,selector=line.split(sep,1)
            selector=selector.strip()
            if len(selector)>160 or not SELECTOR.fullmatch(selector):
                continue
            names=scope.lower().split(',') if scope else []
            if any(not SITE.fullmatch(s.lstrip('~')) for s in names):
                continue
            positive=[s for s in names if not s.startswith('~')]
            if sep=='#@#' and len(positive)!=len(names):
                continue
            for s in positive or ['']:
                put(s,'except' if sep=='#@#' else 'hide',selector)
            for s in names:
                if s.startswith('~'):
                    put(s[1:],'except',selector)
    return {k:{t:sorted(v) for t,v in d.items()} for k,d in rules.items()}

def write_css(lists):
    rules=compile_css(lists)
    # Reusable ad slot markers. Do not hide generic wrappers or player controls.
    generic = set(rules['']['hide'])
    generic.update(['[data-ssp-slot-id]', '[data-ssp-float-slot]', '[data-ssp-popup]',
                    '[data-ad_slot_key]', '[data-legacy-ad-icons]', 'div:has(> .ads-title):has(> [data-ssp-slot-id])', '[data-event="ad_click"]',
                    '.ad-item-ssp', '.adspop', '.article-ads-btn', '.ad-banner',
                    '[data-ad-client][data-ad-slot]', 'ins.adsbygoogle'])
    rules['']['hide'] = sorted(generic)
    count=sum(len(v.get('hide',[])) for v in rules.values())
    print('CSS selector assignments',count,'generic',len(rules['']['hide']))
    if count<10000:
        raise ValueError('Insufficient CSS')
    data=json.dumps(rules,sort_keys=True,separators=(',',':'))
    template=Path('inject.js').read_text()
    Path('cosmetic.js').write_text(template.replace('/*DATA*/{}',data))
    return rules
