import json, re, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SOURCES = json.loads(Path("sources.json").read_text())
HOST = r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}"
BLOCK = re.compile(r"\|\|("+HOST+r")\^")
PATH = re.compile(r"\|\|("+HOST+r")(/[a-z0-9_./?=&%+~:-]+)")
CHECK = "apple.com www.baidu.com www.google.com www.youtube.com github.com raw.githubusercontent.com www.bilibili.com qq.com www.taobao.com".split()

def suffixes(host):
    parts = host.split(".")
    return {".".join(parts[i:]) for i in range(len(parts)-1)}

def fetch(url):
    return subprocess.check_output(["curl","-fsSL","--proto","=https","--retry","3",
                                    "--max-time","90",url]).decode("utf-8-sig").splitlines()

def source(item):
    lines = fetch(item["source"])
    if len(lines)<100 or "Adblock" not in lines[0]:
        raise ValueError(item["id"])
    return lines

def convert(lists, protected):
    blocked, paths, exceptions = {}, {}, set(protected)
    for name, lines in lists.items():
        count = 0
        for line in lines:
            s = line.strip().lower()
            if s.startswith('@@'):
                allow = BLOCK.fullmatch(s[2:])
                if allow:
                    exceptions.add(allow[1])
                continue
            m = BLOCK.fullmatch(s)
            if m and len(m[1])<=253:
                blocked.setdefault(m[1],name)
                count += 1
            p = PATH.fullmatch(s)
            if p and len(p[1])<=253 and 2<len(p[2])<=250:
                paths.setdefault(p.groups(),name)
        print(name,count)
        if count < {"easylist":30000,"zh":2500}.get(name,0):
            raise ValueError(name)
    parents = set()
    for h in exceptions:
        parents.update(suffixes(h))
    safe = {h for h in blocked if h not in parents and not suffixes(h)&exceptions}
    hosts = {h:blocked[h] for h in sorted(safe) if not (suffixes(h)-{h})&safe}
    paths = {(h,p):paths[h,p] for h,p in sorted(paths)
             if h not in parents and not suffixes(h)&exceptions and not suffixes(h)&safe}
    return hosts,paths

def patterns(entries):
    # Quote only regex metacharacters permitted by PATH. No user-supplied regex.
    prefix = r'(?i)^https?://(?:[a-z0-9-]+\.)*(?:'
    group = []
    for host,path in entries:
        fragment = host.replace('.',r'\.')+r'(?::[0-9]+)?'+re.sub(r'([.?+])',r'\\\1',path)
        if sum(map(len,group))+len(fragment)>1700:
            yield prefix+'|'.join(group)+')'
            group = []
        group.append(fragment)
    if group:
        yield prefix+'|'.join(group)+')'

def path_hosts(rows):
    """Derive the gate from the published regex branches, preserving subdomains."""
    names = set()
    for row in rows:
        if row.startswith('#'):
            continue
        if not row.startswith('URL-REGEX,'):
            raise ValueError('Unexpected path rule')
        branches = row.split('*(?:',1)[1][:-1].split('|')
        for branch in branches:
            host, delimiter, _ = branch.partition('(?::[0-9]+)?/')
            host = host.replace(r'\.', '.')
            if not delimiter or not re.fullmatch(HOST,host):
                raise ValueError('Unrecognized host in path pattern')
            names.add(host)
    return names

def write_gate(rows, expected):
    names = path_hosts(rows)
    if not names or names != expected:
        raise ValueError('Path host coverage mismatch')
    print('Path hosts',len(names))
    Path('path-hosts.txt').write_text(
        '# Derived from paths.list. Attribution and licenses: https://github.com/burgess/surge-easylist\n'
        + ''.join('.'+name+'\n' for name in sorted(names)))

def outputs(hosts, paths):
    domains, urls = [], []
    for item in SOURCES:
        key = item['id']
        header = "# " + item['title'] + " | " + item['source'] + " | " + item['license']
        domains.append(header)
        urls.append(header)
        domains.extend('.'+h for h,k in hosts.items() if k==key)
        for pattern in patterns(pair for pair,k in paths.items() if k==key):
            re.compile(pattern)
            urls.append('URL-REGEX,'+pattern)
    write_gate(urls, {h for h,p in paths})
    for name, rows in [('domains.txt',domains),('paths.list',urls)]:
        path = Path(name)
        old = len(path.read_text().splitlines()) if path.exists() else 0
        if old and not 0.8*old <= len(rows) <= 1.2*old:
            raise ValueError("Unexpected size: "+name)
        path.write_text("# Converted from upstream lists. Attribution and licenses: https://github.com/burgess/surge-easylist\n"+'\n'.join(rows)+'\n')

if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        lists = dict(zip([s["id"] for s in SOURCES],pool.map(source,SOURCES)))
    hosts,paths = convert(lists,Path("allow.txt").read_text().split())
    psl = set(fetch("https://publicsuffix.org/list/public_suffix_list.dat"))
    if not {"com","co.uk","github.io"} <= psl:
        raise ValueError("Invalid public suffix list")
    for h in set(hosts)|{h for h,p in paths}:
        if h in psl or "*."+h.split(".",1)[1] in psl:
            print("Skipping public suffix",h)
            hosts.pop(h,None)
            paths = {pair:k for pair,k in paths.items() if pair[0]!=h}
    if any(suffixes(h)&hosts.keys() for h in CHECK) or len(hosts)<50000 or len(paths)<1000:
        raise ValueError("Unexpected match or size")
    print("Domains",len(hosts),"URL paths",len(paths))
    outputs(hosts,paths)
