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

class TestCosmetic(unittest.TestCase):
    def test_scope(self):
        from cosmetic import compile_css
        data=compile_css({'sample':['##.ad','site.org#@#.ad','~site.org##.sponsor',
            'site.org##.wrapper > .ad-box','##.bad</style><script>','##+js(test)','##.bad{color:red}',
            '@@||site.org^$generichide']})
        self.assertEqual(data['']['hide'],['.ad','.sponsor'])
        self.assertEqual(data['site.org']['except'],['.ad','.sponsor'])
        self.assertEqual(data['site.org']['hide'],['.wrapper > .ad-box'])
        self.assertEqual(data['site.org']['skip'],['generichide'])

class TestModule(unittest.TestCase):
    def test_exact_intersection(self):
        from module_builder import selected,render
        candidates = ['video.example.org','www.paypal.com','mail.qq.com','github.com',
                      'secure.test.org','bank.test.org','health.org','d.gov.uk','example.net',
                      'test.cn','www.sensitive.org','news.org','skip.org','blocked.org']
        css={h:{'hide':['.ad']} for h in candidates if h!='news.org'}
        css['skip.org']['skip']=['elemhide']
        paths=[(h,'/ads') for h in candidates if h!='test.cn']
        picked=selected(css,paths,{'blocked.org'},{'example.net'},{'sensitive.org'})
        self.assertEqual(picked,{'video.example.org'})
        text=render('',picked)
        self.assertIn('hostname = %APPEND% ',text)
        self.assertIn(', video.example.org, ',text)
        self.assertIn('-*.paypal.com',text)
        self.assertTrue(text.index('-*.paypal.com') < text.index('{{{extra_mitm}}}'))
        expr=re.compile(text.split('pattern=')[1].split(',')[0])
        for url in ['https://www.example.org/', 'https://elsewhere.org/articles/1.html?x=.jpg',
                    'http://news.example.com/read/1','https://mobile.example.org/page.php?id=1']:
            self.assertTrue(expr.match(url))
        for asset in ['a.js?v=1','b.JPG','video.m3u8','stream.ts','style.css']:
            self.assertFalse(expr.match('https://cdn.example.org/'+asset))
