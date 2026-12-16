import re
import subprocess
from pathlib import Path

SOURCES = {
    "EasyList": ("https://easylist.to/easylist/easylist.txt", 30000),
    "EasyList China": ("https://easylist-downloads.adblockplus.org/easylistchina.txt", 2500),
}
HOST = r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}"
BLOCK = re.compile(r"\|\|("+HOST+r")\^")
EXCEPTION = re.compile(r"@@(?:\|\||\|?https?://)(?:\*\.)?("+HOST+r")(?=[$^/:?]|$)")
CHECK = "apple.com www.baidu.com www.google.com www.youtube.com github.com raw.githubusercontent.com www.bilibili.com qq.com www.taobao.com".split()

def suffixes(host):
    parts = host.split(".")
    return {".".join(parts[i:]) for i in range(len(parts)-1)}

def convert(lists, protected, enhanced=False):
    hosts, exceptions = set(), set(protected)
    for name, (lines, minimum) in lists.items():
        found = set()
        for line in lines:
            line = line.strip().lower()
            match = BLOCK.fullmatch(line)
            if match and len(match[1]) <= 253:
                found.add(match[1])
            allow = EXCEPTION.match(line)
            # Enhanced keeps unconditional host exceptions, but cannot express path/site exceptions.
            if allow and (not enhanced or BLOCK.fullmatch(line[2:])):
                exceptions.add(allow[1])
        print(name, len(found))
        if len(found) < minimum:
            raise ValueError("Too few domains in " + name)
        hosts.update(found)
    parents = set()
    for host in exceptions:
        parents.update(suffixes(host))
    safe = {h for h in hosts - parents if not suffixes(h) & exceptions}
    return sorted(h for h in safe if not (suffixes(h)-{h}) & safe)

def fetch(url):
    return subprocess.check_output(["curl","-fsSL","--proto","=https","--retry","3",
                                    "--max-time","90",url]).decode("utf-8-sig").splitlines()

if __name__ == "__main__":
    lists = {}
    for name,(url,minimum) in SOURCES.items():
        lines = fetch(url)
        if not lines[0].startswith("[Adblock Plus") or "! Title: "+name not in lines[:15]:
            raise ValueError("Unexpected response for "+name)
        lists[name] = (lines,minimum)
    psl = set(fetch("https://publicsuffix.org/list/public_suffix_list.dat"))
    if not {"com","co.uk","github.io"} <= psl:
        raise ValueError("Invalid public suffix list")
    protected = set(Path("allow.txt").read_text().split())
    for enhanced, filename in [(False, "domains.txt"), (True, "enhanced.txt")]:
        hosts = convert(lists,protected,enhanced)
        if any(h in psl or "*."+h.split(".",1)[1] in psl for h in hosts):
            raise ValueError("Public suffix in output")
        if any(suffixes(h) & set_hosts for set_hosts in [set(hosts)] for h in CHECK):
            raise ValueError("Unexpected match")
        path = Path(filename)
        old = path.read_text().count("\n.") if path.exists() else 0
        if len(hosts)<35000 or (old and not 0.8*old <= len(hosts) <= 1.2*old):
            raise ValueError("Unexpected output size")
        print("Published domains",len(hosts))
        path.write_text("# Adapted from EasyList and EasyList China by The EasyList authors (https://easylist.to/)\n"
                        "# CC BY-SA 3.0 https://creativecommons.org/licenses/by-sa/3.0/\n"
                        + "".join("."+h+"\n" for h in hosts))
