import json
from pathlib import Path
import tempfile
import unittest
from contextlib import chdir
from skill import workshop as w


class TestGrounding(unittest.TestCase):
    def row(self,text,**values):
        item = next(w.blocks(text))
        item.update(raw=json.dumps({'status':'confirmed', **dict.fromkeys(w.FIELDS,''), **values}),
                    finish='stop',seconds=1)
        return w.normalize(item,1)

    def test_invented_room_is_removed(self):
        r=self.row('🎨 Jo leads ink',title='ink',room='Bay 4',host='Jo')
        self.assertEqual(r['fields']['room'],'')
        self.assertIn('Unsupported room',r['flags'])
        self.assertEqual(r['spans']['host'],[2,4])

    def test_malformed_answer(self):
        for value in ['oops','null','{}']:
            r=w.normalize(dict(text='x',first=1,last=1,raw=value,finish='stop',seconds=1),1)
            self.assertEqual(r['status'],'invalid')

    def test_missing_and_competing_times(self):
        self.assertEqual(self.row('9:00')['fields']['end'],'')
        self.assertEqual(self.row('09:00-10:00 or 12:00-14:00')['fields']['start'],'')
        self.assertEqual(self.row('2027-04-03 or 2027-04-06')['fields']['date'],'')
        self.assertIn('Check clock or time zone',self.row('12:00-13:00 UTC')['flags'])

    def test_span_and_block_alignment(self):
        rows=list(w.blocks('\nOne\nTwo\n \n\nThree\n'))
        self.assertEqual([r['first'] for r in rows],[2,6])
        with self.assertRaises(ValueError):
            w.deliver('One\nTwo\n\nWrong',{'records':rows},'','')

    def test_render_untrusted_source(self):
        text='=SUM(1,1)</script><script>alert(1)</script>'
        item=dict(text=text,first=1,last=1,raw='{}',finish='length',seconds=1)
        with tempfile.TemporaryDirectory() as d, chdir(d):
            w.deliver(text,{'records':[item]},'/*DATA*/','')
            self.assertNotIn('</script>',(Path(d)/'review.html').read_text())
            self.assertIn("'=SUM",(Path(d)/'review.csv').read_text(encoding='utf8'))


if __name__=='__main__':
    unittest.main()
