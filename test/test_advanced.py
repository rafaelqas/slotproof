"""Routing, evidence and protocol contracts. These tests never provide model predictions."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from skill.workshop import questions, evidence, task, refine
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'lab'))
from blind import validate_key, input_digest, write, grade, OUTPUTS, ROOT, hashes
from assessment import changes


def routes(text,**fields):
    claim=dict(title='Drawing',room='Hall A',status='confirmed',host='Alex',bring='')
    return dict(questions(text,{**claim,**fields}))


class Semantics(unittest.TestCase):
    def test_two_directions_and_time_ambiguity(self):
        text='New time 16:00–17:00 instead of 18:00-19:00.'
        pair=routes(text)['slot']
        self.assertEqual(pair,['16:00–17:00','18:00-19:00',''])
        self.assertIn(pair[0],task(text,'slot',pair)[1])
        self.assertNotIn('slot',routes('New time 11:00-12:00 or 12:00-13:00?'))
        self.assertNotIn('slot',routes('Mudou para 11:00-12:00 ou 13:00-14:00.'))

    def test_already_supported_destination_and_stale_literal(self):
        t='Drawing with Alex moved from Hall A to Hall B.'
        self.assertIn('Hall B',routes(t)['room'])
        self.assertNotIn('room',routes(t,room='Hall B'))
        t='Mudança de local: de Sala Sol para Sala Viva.'
        self.assertIn('Sala Viva',routes(t,room='Sala Sol')['room'])
        self.assertNotIn('room',routes(t,room='Sala Viva'))

    def test_teacher_swap_and_missing_title(self):
        self.assertIn('Lúcia',routes('Lúcia replaces Alex at Hall A.')['host'])
        self.assertNotIn('host',routes('Lúcia replaces Alex at Hall A.',host='Lúcia'))
        self.assertIn('North Wing',routes('That class moved to North Wing.',title='',room='',host='')['room'])

    def test_material_responsibility_and_mixed_request(self):
        self.assertEqual(routes('Gloves are provided.',bring='Gloves')['bring'],['PROVIDED','REQUIRED',''])
        self.assertEqual(routes('Tintas fornecidas. Traga um avental.',bring='Tintas')['bring'],['um avental',''])
        self.assertNotIn('bring',routes('Do not bring pens.'))
        self.assertNotIn('bring',routes('Não traga argila.'))
        self.assertNotIn('bring',routes('Bring paper. Tape supplied.',bring='paper'))

    def test_preserve_first_reading_and_reject_wrong_question(self):
        claim=dict(title='Drawing',room='',status='confirmed',host='Alex',bring='')
        t='Drawing with Alex at Hall B.'
        opts=routes(t,room='')['room']
        question,prompt=task(t,'room',opts)
        self.assertIn(t,prompt)
        with self.assertRaisesRegex(ValueError,'prompt'):
            refine({'text':t},claim,[dict(key='room',question=question,options=opts,request='wrong')])
        self.assertEqual(claim['room'],'')

    def test_heading_repair_does_not_prepend_articles(self):
        for source,expected in [('The Plan with Li','Plan'),('Floor Plan with Li','Floor Plan')]:
            original=dict(title='Plan',room='',status='confirmed',host='Li',bring='')
            self.assertEqual(refine({'text':source},original,[])[0]['title'],expected)

    def test_no_new_question_for_ordinary_confirmed_event(self):
        self.assertEqual(routes('2027-03-01, 10:00-11:00. Drawing with Alex at Hall A.'),{})


class ReviewProtocol(unittest.TestCase):
    def test_grade_rejects_mismatched_commitments_and_changed_predictions(self):
        from shutil import copyfile
        source=ROOT/'trials/advanced/contrast/adaptive'
        answers=ROOT/'lab/contrast'
        with TemporaryDirectory() as tmp:
            base=Path(tmp)
            for name in (*OUTPUTS,'prediction-lock.json'):
                copyfile(source/name,base/name)
            digest=hashes(base,['prediction-lock.json'])['prediction-lock.json']
            key=hashes(answers,['lock.json'])['lock.json']
            with self.assertRaisesRegex(ValueError,'prediction lock'):
                grade(base,answers,'bad',key)
            with self.assertRaisesRegex(ValueError,'key commitment'):
                grade(base,answers,digest,'bad')
            with (base/'agenda.json').open('a') as f:
                f.write(' ')
            with self.assertRaisesRegex(ValueError,'Changed predictions'):
                grade(base,answers,digest,key)
            self.assertFalse((base/'assessment.json').exists())

    def test_bad_label_count_and_duplicate_slate(self):
        row=dict(language='pt',labels=['confirmed']+['']*7)
        valid=dict(id=1,fields=['']*6)
        validate_key([row],[valid],1)
        for rows,slate in [([],[]),([row],[valid,valid]),([{**row,'parent':1}],[])]:
            with self.assertRaises(ValueError):
                validate_key(rows,slate,1)

    def test_commitments_are_write_once_and_input_is_normalized(self):
        with TemporaryDirectory() as d:
            a=Path(d)/'input.txt'
            a.write_bytes(b'\xef\xbb\xbfA\r\nB')
            h=input_digest(a)
            a.write_bytes(b'A\nB')
            self.assertEqual(input_digest(a),h)
            record=Path(d)/'lock.json'
            write(record,{})
            with self.assertRaises(FileExistsError):
                write(record,{})

    def test_record_omissions_separately_from_wrong_values(self):
        correct=['confirmed','X','B','Ada','','2030-01-02','08:00','09:00']
        old=['confirmed','X','A','','','','','']
        new=[*correct[:4],'error',*correct[5:]]
        delta=changes([correct],[old],[new])
        self.assertIn('1.room',delta['fixed'])
        self.assertNotIn('1.room',delta['recovered'])
        self.assertIn('1.host',delta['recovered'])
        self.assertEqual(delta['regressed'],['1.bring'])
