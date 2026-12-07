# python3 -m unittest discover -s tests
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import kitprint as K

EX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'examples')
read = lambda n: open(os.path.join(EX, n), encoding='utf-8').read()


class KitprintTest(unittest.TestCase):
    def test_same_code_with_new_names_addresses_and_padding_has_one_fingerprint(self):
        a, n = K.fingerprint(read('site-a.js'))
        b, _ = K.fingerprint(read('site-b.js'))
        self.assertTrue(a and a == b and n >= K.MIN_TOKENS)
        self.assertEqual(K.similarity(read('site-a.js'), read('site-b.js')), 1.0)

    def test_different_code_has_a_different_fingerprint_and_low_similarity(self):
        a, _ = K.fingerprint(read('site-a.js'))
        c, _ = K.fingerprint(read('unrelated.js'))
        self.assertTrue(c and c != a)
        self.assertLess(K.similarity(read('site-a.js'), read('unrelated.js')), 0.3)

    def test_a_small_script_has_no_fingerprint(self):
        self.assertEqual(K.fingerprint('var a = 1;')[0], None)
        self.assertEqual(K.fingerprint(None)[0], None)

    def test_api_names_are_kept_so_what_a_script_does_still_counts(self):
        send = 'function f(a){return ethereum.request({method:"x",params:[a]});}' * 12
        other = 'function f(a){return something.request({method:"x",params:[a]});}' * 12
        self.assertNotEqual(K.fingerprint(send)[0], K.fingerprint(other)[0])

    def test_inline_scripts_are_read_out_of_html_and_data_blocks_are_not(self):
        html = ('<html><head><script type="application/ld+json">{"a":1}</script><script src="x.js"></script></head>'
                '<body><script>' + read('site-a.js') + '</script></body></html>')
        s = K.inline_scripts(html)
        self.assertEqual(len(s), 1)
        self.assertEqual(K.fingerprint(s[0])[0], K.fingerprint(read('site-a.js'))[0])

    def test_nothing_is_executed(self):
        src = open(K.__file__, encoding='utf-8').read()
        self.assertNotIn('subprocess', src)
        self.assertNotIn('urllib', src)
        self.assertNotRegex(src, r'\beval\(|\bexec\(')


if __name__ == '__main__':
    unittest.main()
