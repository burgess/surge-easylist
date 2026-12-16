import unittest
from build import convert

class TestRules(unittest.TestCase):
    def test_filters(self):
        lines = ['||ads.example.org^','||img.ads.example.org^','||a.com^$third-party',
                 '||b.com/path','||c.com^','@@||cdn.c.com/file','||d.com^',
                 '||e.net^$image','##.ad','||127.0.0.1^','||*.example.net^']
        self.assertEqual(convert({'test':(lines,0)}, {'d.com'}), ['ads.example.org'])

    def test_truncated(self):
        with self.assertRaises(ValueError):
            convert({'test':([],1)}, set())

    def test_enhanced(self):
        rules = ['||a.com^','@@||a.com/file','||b.com^','@@||b.com^',
                 '||c.com^$third-party','||d.com^','||f.com^','@@||sub.f.com^']
        self.assertEqual(convert({'test':(rules,0)}, {'d.com'}, True), ['a.com'])
