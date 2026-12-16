from pathlib import Path
import re,unittest
from build import convert,patterns,path_hosts

class TestRules(unittest.TestCase):
    def test_filters(self):
        rules = ['||a.com^','@@||a.com/file','||b.com^','@@||b.com^',
                 '||c.com^$third-party','||d.com^','||f.com^','@@||sub.f.com^',
                 '||ad.a.com^','||test.org/js/a.js?x=','||test.org/ad/$image',
                 '||test.org^$domain=abc.com','||test.org/foo*bar','##.ads']
        hosts, paths = convert({'test':rules}, {'d.com'})
        self.assertEqual(list(hosts), ['a.com'])
        self.assertEqual(list(paths), [('test.org','/js/a.js?x=')])
        regex = re.compile(next(patterns(paths)))
        for host in ['https://test.org','http://cdn.test.org:8080']:
            self.assertTrue(regex.match(host+'/js/a.js?x=1'))
            for tail in ['/js/axjs?x=','/js/a.js','/watch','/js/a.jsax=']:
                self.assertFalse(regex.match(host+tail))
        self.assertFalse(regex.match('https://nottest.org/js/a.js?x=1'))

    def test_truncated(self):
        with self.assertRaises(ValueError):
            convert({'easylist':[]},set())

class TestModule(unittest.TestCase):
    def test_module_scope(self):
        mod=Path("EasyList.sgmodule").read_text()
        sections=[line for line in mod.splitlines() if line.startswith('[')]
        self.assertEqual(sections,['[Rule]','[MITM]','[Body Rewrite]'])
        args = next(s for s in mod.splitlines() if s.startswith("#!arguments=")).split("=",1)[1].split(",")
        names = ["host_%02d"%i for i in range(1,21)]
        self.assertEqual(args,[name+":off.invalid" for name in names])
        self.assertEqual(mod.split("[MITM]")[1].split("[Body Rewrite]")[0].strip(),
                         "hostname = %APPEND% "+", ".join(prefix+"{{{"+name+"}}}" for name in names for prefix in ("","*.")))
        self.assertNotIn("script-path",mod)
        root="https://raw.githubusercontent.com/burgess/surge-easylist/main/"
        self.assertIn(f"DOMAIN-SET,{root}domains.txt,REJECT,update-interval=86400",mod)
        self.assertIn(f"AND,((DOMAIN-SET,{root}path-hosts.txt,update-interval=86400),(RULE-SET,{root}paths.list,update-interval=86400)),REJECT",mod)
        self.assertIn("display:none!important",mod)
        self.assertEqual(mod.count("http-response "),2)
        _,url,*pairs=mod.split("[Body Rewrite]")[1].strip().splitlines()[0].split()
        self.assertEqual(len(pairs),12)
        for name in ['/', '/archive/1.html?x=foo.png', '/player.php', '/view?id=5']:
            self.assertTrue(re.match(url,'https://example.org'+name))
        for ext in ['ts','m3u8','woff2','m4s','mp4','heic','mov','flac','wasm']:
            self.assertFalse(re.match(url,'https://example.org/file.'+ext+'?v=3'))

    def test_gate_coverage(self):
        rows=Path("paths.list").read_text().splitlines()
        entries=Path("path-hosts.txt").read_text().splitlines()
        self.assertEqual([line for line in entries if not line.startswith("#")],
                         ["."+h for h in sorted(path_hosts(rows))])
        pairs=[("example.org","/ad.js"),("example.org","/track"),("ad.test.org","/b?x")]
        self.assertEqual(path_hosts(["URL-REGEX,"+r for r in patterns(pairs)]),
                         {"example.org","ad.test.org"})

    def test_native_player_fallback(self):
        mod=Path("EasyList.sgmodule").read_text()
        def rewrite(html):
            for line in mod.splitlines():
                if line.startswith('http-response ') and 'el_disabled_' in line:
                    _,url,*pairs=line.split()
                    self.assertTrue(re.match(url,'https://example.org/watch.html'))
                    for pattern,replacement in zip(pairs[::2],pairs[1::2]):
                        html=re.sub(pattern,replacement.replace('$1',r'\g<1>'),html)
            return html
        player = """<div class="dplayer defplay" data-config='{"live":false,"pre_ads":[{}],"post_ads":[],"pause_ads":[],"ssp_ads":{},"video":{"url":"movie"}}'>"""
        clean = rewrite(player)
        self.assertEqual(clean.count("el_disabled_"),4)
        self.assertEqual(clean.replace("el_disabled_",""),player)
        self.assertEqual(rewrite(clean),clean)
        for item in (player.replace("false","true"),player.replace("dplayer","gallery"),player.replace('"video"', '"other"')):
            self.assertEqual(rewrite(item),item)

    def test_mitm_suffix(self):
        from fnmatch import fnmatchcase
        hosts = Path("EasyList.sgmodule").read_text().split("hostname = %APPEND% ")[1].splitlines()[0]
        for i in range(1,21):
            value = {1:"example.org", 20:"www.example.net"}.get(i,"off.invalid")
            hosts = hosts.replace("{{{host_%02d}}}"%i,value)
        def matches(host):
            return any(fnmatchcase(host,pattern) for pattern in hosts.split(", "))
        for host in ["example.org","www.example.org","a.b.example.org","www.example.net","m.www.example.net"]:
            self.assertTrue(matches(host))
        for host in ["notexample.org","example.org.other.com","example.net","other.example.net"]:
            self.assertFalse(matches(host))

    def test_inline_preroll(self):
        mod=Path("EasyList.sgmodule").read_text()
        self.assertIn("ins.adsbytrafficjunky",mod)
        self.assertIn("li.tjListItem,li.js-nativeTjMob",mod)
        self.assertIn(":has(>.watchpageAd:only-child)",mod)
        self.assertNotIn(":has(.adsRemoveButtonWrapper)",mod)
        self.assertNotIn(":has(>.adsRemoveButtonWrapper)",mod)
        _,_,*pairs=mod.split("[Body Rewrite]")[1].strip().splitlines()[0].split()
        rule,replacement=pairs[-2:]
        fragment=("adRolls: Self.showPreroll(flashvars.adRollGlobalConfig) && showPrerollVar "
                  "? Self.appendScreenDimensionsToPreroll(flashvars.adRollGlobalConfig) : []")
        before="{src:videoSource,"+fragment+",autoplay:false}"
        after="{src:videoSource,adRolls:[],autoplay:false}"
        self.assertEqual(re.sub(rule,replacement,before),after)
        for item in [after,"adRolls: other()",fragment.replace("showPrerollVar","other")]:
            self.assertEqual(re.sub(rule,replacement,item),item)

    def test_outstream_and_interstitial(self):
        mod=Path("EasyList.sgmodule").read_text()
        self.assertIn("li.js-outstreamTJ,li.relatedOutstream,li.outStreamAd",mod)
        _,url,pattern,replacement=mod.splitlines()[-1].split()
        self.assertTrue(re.match(url,'https://example.org/interstitial?viewkey=abc123'))
        self.assertFalse(re.match(url,'https://example.org/view_video.php?viewkey=abc123'))
        src="automaticRedirectTimer = 12000,\n continueToVideoUrl = '/view_video.php?viewkey=abc123', interstitial = JSON.parse('{}')"
        self.assertEqual(re.sub(pattern,replacement,src),src.replace("automaticRedirectTimer = 12000","automaticRedirectTimer=0"))
        for other in [src.replace('/view_video.php','/account'),src.replace('interstitial','other'),src.replace('/view_video.php','https://example.org/view_video.php')]:
            self.assertEqual(re.sub(pattern,replacement,other),other)
