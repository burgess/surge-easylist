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
