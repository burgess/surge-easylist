from pathlib import Path
import re,unittest
from build import convert,patterns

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
        names = ["extra_mitm"]+["host_%02d"%i for i in range(2,21)]
        self.assertEqual(args,[name+":off.invalid" for name in names])
        self.assertEqual(mod.split("[MITM]")[1].split("[Body Rewrite]")[0].strip(),
                         "hostname = %APPEND% "+", ".join("{{{"+name+"}}}" for name in names))
        self.assertNotIn("script-path",mod)
        for name in ("domains.txt","paths.list"):
            self.assertIn("/main/"+name+",REJECT,update-interval=86400",mod)
        self.assertIn("display:none!important",mod)
        self.assertEqual(mod.count("http-response "),5)

    def test_native_player_fallback(self):
        mod=Path("EasyList.sgmodule").read_text()
        def rewrite(html):
            for line in mod.splitlines():
                if line.startswith('http-response ') and 'el_disabled_' in line:
                    _,url,pattern,replacement=line.split()
                    self.assertTrue(re.match(url,'https://example.org/watch.html'))
                    html=re.sub(pattern,replacement.replace('$1',r'\g<1>'),html)
            return html
        player = """<div class="dplayer defplay" data-config='{"live":false,"pre_ads":[{}],"post_ads":[],"pause_ads":[],"ssp_ads":{},"video":{"url":"movie"}}'>"""
        clean = rewrite(player)
        self.assertEqual(clean.count("el_disabled_"),4)
        self.assertEqual(clean.replace("el_disabled_",""),player)
        self.assertEqual(rewrite(clean),clean)
        for item in (player.replace("false","true"),player.replace("dplayer","gallery"),player.replace('"video"', '"other"')):
            self.assertEqual(rewrite(item),item)
