from unittest import TestCase
import attachments
from attachments import (attach_options, plan_attachment, CHAT_MAX, RECAP_MEDIA_MAX, RECAP_NOTES_MAX,
                         MEDIA, NOTES, PHOTOS)

YES = lambda: True
MB = 1024**2
SESSIONS = {'punch': dict(id='s-punch', agent='punch', side='work'),
            'caesar': dict(id='s-caesar', agent='caesar', side='personal')}


def plan(scope='work', kind='photo', name='whiteboard.jpg', size=2 * MB, sessions=SESSIONS, calls=None, **more):
    def read_session(agent):
        if calls is not None:
            calls.append(agent)
        return sessions[agent]
    return plan_attachment(authorize=YES, read_session=read_session, scope=scope, kind=kind, name=name,
                           size=size, **more)


class Owner(TestCase):
    def test_nothing_is_looked_up_without_owner(self):
        calls = []
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            with self.assertRaises(PermissionError):
                attach_options(authorize=no, scope='work')
            with self.assertRaises(PermissionError):
                plan_attachment(authorize=no, read_session=calls.append, scope='work', kind='photo',
                                name='a.jpg', size=1)
        self.assertEqual(calls, [])

    def test_bad_input(self):
        for scope in ('both', None, 'punch'):
            with self.assertRaises(ValueError): attach_options(authorize=YES, scope=scope)
            with self.assertRaises(ValueError): plan(scope=scope)
        with self.assertRaises(ValueError): attach_options(authorize=YES, scope='all', agent='mo')
        with self.assertRaises(ValueError): plan(kind='video')
        with self.assertRaises(ValueError): plan(kind=None)
        for size in (0, -1, 1.5, '2', None, True):
            with self.assertRaises(ValueError): plan(size=size)
        for name in ('whiteboard', '', None, '.jpg', 'jpg.', 7):
            with self.assertRaises(ValueError): plan(name=name)
        with self.assertRaises(ValueError): plan(kind='call', name='call.m4a', choice='summarize')


class Destination(TestCase):
    def test_all_scope_asks_first_and_plans_nothing(self):
        calls = []
        r = plan(scope='all', calls=calls)
        self.assertEqual(r, attach_options(authorize=YES, scope='all'))
        self.assertEqual((r['step'], r['upload']), ('pick_destination', False))
        self.assertEqual(r['prompt'], 'Is this work or personal? It only goes to that agent.')
        self.assertEqual([(p['agent'], p['side'], p['label']) for p in r['picks']],
                         [('punch', 'work', 'Work, to Punch'), ('caesar', 'personal', 'Personal, to Caesar')])
        self.assertEqual(calls, [])
        self.assertEqual(sorted(r), ['picks', 'prompt', 'step', 'upload'])  # nothing about the file

    def test_all_scope_asks_first_even_for_a_call_recording(self):
        calls = []
        r = plan(scope='all', kind='call', name='call.m4a', choice='recap', calls=calls)
        self.assertEqual(r['step'], 'pick_destination')
        self.assertEqual(calls, [])

    def test_after_the_pick_it_goes_to_that_agent_only(self):
        for agent, side in (('punch', 'work'), ('caesar', 'personal')):
            calls = []
            r = plan(scope='all', agent=agent, calls=calls)
            self.assertEqual(r, dict(step='attach', upload=True, agent=agent, side=side, kind='photo',
                                     ending='jpg', goes_to='chat', session='s-' + agent))
            self.assertEqual(calls, [agent])

    def test_work_and_personal_need_no_pick(self):
        self.assertEqual(plan(scope='work')['agent'], 'punch')
        self.assertEqual(plan(scope='personal')['agent'], 'caesar')
        self.assertEqual(plan(scope='work', agent='punch')['session'], 's-punch')

    def test_the_other_sides_agent_is_refused(self):
        calls = []
        with self.assertRaises(ValueError): plan(scope='work', agent='caesar', calls=calls)
        with self.assertRaises(ValueError): plan(scope='personal', agent='punch', calls=calls)
        with self.assertRaises(ValueError): attach_options(authorize=YES, scope='work', agent='caesar')
        with self.assertRaises(ValueError): plan(scope='all', agent='mo', calls=calls)
        self.assertEqual(calls, [])

    def test_a_session_from_the_other_side_is_refused(self):
        swapped = {'punch': SESSIONS['caesar'], 'caesar': SESSIONS['punch']}
        with self.assertRaises(ValueError): plan(scope='work', sessions=swapped)
        with self.assertRaises(ValueError): plan(scope='personal', sessions=swapped)
        mixed = {'punch': dict(id='s', agent='punch', side='personal')}
        with self.assertRaises(ValueError): plan(scope='work', sessions=mixed)
        with self.assertRaises(ValueError): plan(scope='work', sessions={'punch': None})
        with self.assertRaises(ValueError): plan(scope='work', sessions={'punch': dict(agent='punch', side='work')})

    def test_the_file_name_is_not_handed_back(self):
        for r in (plan(name='Vela term sheet.PDF', kind='file'),
                  plan(name='Vela call.m4a', kind='call'),
                  plan(name='Vela call.m4a', kind='call', choice='recap')):
            self.assertNotIn('Vela', repr(r))
        self.assertEqual(plan(name='Vela term sheet.PDF', kind='file')['ending'], 'pdf')


class Options(TestCase):
    def test_punch_gets_three_choices_as_in_the_prototype(self):
        r = attach_options(authorize=YES, scope='work')
        self.assertEqual((r['step'], r['upload'], r['agent'], r['side']), ('choose', False, 'punch', 'work'))
        self.assertEqual(r['note'], 'Goes to Punch only.')
        self.assertEqual([(o['kind'], o['label'], o['detail']) for o in r['options']],
                         [('photo', 'Photo or screenshot', 'From your camera or gallery'),
                          ('file', 'File', 'A document, spreadsheet or PDF'),
                          ('call', 'Call recording or meeting notes', 'Punch can turn it into a recap')])

    def test_caesar_gets_no_call_recording_choice(self):
        for r in (attach_options(authorize=YES, scope='personal'),
                  attach_options(authorize=YES, scope='all', agent='caesar')):
            self.assertEqual(r['note'], 'Goes to Caesar only.')
            self.assertEqual([o['kind'] for o in r['options']], ['photo', 'file'])

    def test_all_scope_with_a_pick_shows_that_agents_choices(self):
        self.assertEqual(attach_options(authorize=YES, scope='all', agent='punch'),
                         attach_options(authorize=YES, scope='work'))


class Kinds(TestCase):
    def test_endings_by_kind(self):
        for ending in PHOTOS:
            self.assertEqual(plan(name='x.' + ending.upper())['ending'], ending)
        for ending in ('pdf', 'docx', 'xlsx', 'pptx', 'csv', 'txt', 'md'):
            self.assertEqual(plan(kind='file', name='x.' + ending)['step'], 'attach')
        for kind, name in (('photo', 'x.pdf'), ('photo', 'x.m4a'), ('file', 'x.exe'), ('file', 'x.jpg'),
                           ('call', 'x.pdf'), ('call', 'x.jpg'), ('file', 'x.tar.gz')):
            with self.assertRaises(ValueError): plan(kind=kind, name=name)

    def test_recap_endings_match_the_existing_capture(self):
        self.assertEqual(set(MEDIA), {'m4a', 'mp4', 'mov', 'mp3', 'wav', 'ogg', 'webm', 'flac'})
        self.assertEqual(set(NOTES), {'txt', 'md', 'vtt', 'srt', 'docx'})
        self.assertEqual((RECAP_MEDIA_MAX, RECAP_NOTES_MAX), (512 * MB, 2 * MB))

    def test_too_large_to_attach(self):
        self.assertEqual(plan(size=CHAT_MAX)['step'], 'attach')
        calls = []
        with self.assertRaises(ValueError): plan(size=CHAT_MAX + 1, calls=calls)
        with self.assertRaises(ValueError): plan(scope='personal', kind='file', name='x.mp4', size=CHAT_MAX + 1)
        self.assertEqual(calls, [])


class Recap(TestCase):
    def test_a_call_recording_offers_the_existing_recap_and_uploads_nothing(self):
        calls = []
        r = plan(kind='call', name='call.m4a', size=10 * MB, calls=calls)
        self.assertEqual((r['step'], r['upload'], r['agent'], r['side']), ('offer_recap', False, 'punch', 'work'))
        self.assertEqual(r['title'], 'This looks like a call')
        self.assertIn('Post-meeting download', r['text'])
        self.assertEqual(r['choices'], [dict(choice='recap', label='Run the recap'),
                                        dict(choice='attach', label='Just attach it')])
        self.assertEqual(calls, [])
        self.assertNotIn('session', r)

    def test_run_the_recap_goes_to_post_meeting_and_not_to_chat(self):
        calls = []
        r = plan(kind='call', name='call.m4a', size=300 * MB, choice='recap', calls=calls)
        self.assertEqual(r, dict(step='recap', upload=True, agent='punch', side='work', kind='call', ending='m4a',
                                 goes_to='post_meeting', source='recording'))
        self.assertEqual(calls, [])  # the open chat and its draft are not touched

    def test_meeting_notes_go_in_as_notes(self):
        r = plan(kind='call', name='notes.docx', size=MB, choice='recap')
        self.assertEqual((r['goes_to'], r['source']), ('post_meeting', 'notes'))

    def test_just_attach_it_goes_to_punchs_chat(self):
        calls = []
        r = plan(kind='call', name='call.m4a', size=10 * MB, choice='attach', calls=calls)
        self.assertEqual(r, dict(step='attach', upload=True, agent='punch', side='work', kind='call', ending='m4a',
                                 goes_to='chat', session='s-punch'))
        self.assertEqual(calls, ['punch'])

    def test_a_recording_added_as_a_file_gets_the_same_offer_at_work(self):
        r = plan(kind='file', name='zoom.mp4', size=10 * MB)
        self.assertEqual(r['step'], 'offer_recap')
        self.assertEqual(plan(kind='file', name='zoom.mp4', size=10 * MB, choice='recap')['source'], 'recording')
        self.assertEqual(plan(kind='file', name='zoom.mp4', size=10 * MB, choice='attach')['goes_to'], 'chat')

    def test_documents_added_as_a_file_get_no_offer(self):
        self.assertEqual(plan(kind='file', name='notes.txt')['step'], 'attach')
        with self.assertRaises(ValueError): plan(kind='file', name='notes.txt', choice='recap')
        with self.assertRaises(ValueError): plan(kind='photo', choice='attach')

    def test_caesar_never_gets_a_recap_or_a_call_recording(self):
        calls = []
        for scope, more in (('personal', {}), ('all', dict(agent='caesar'))):
            with self.assertRaises(ValueError): plan(scope=scope, kind='call', name='call.m4a', calls=calls, **more)
            with self.assertRaises(ValueError):
                plan(scope=scope, kind='file', name='voice.m4a', choice='recap', calls=calls, **more)
        self.assertEqual(calls, [])
        r = plan(scope='personal', kind='file', name='voice.m4a')
        self.assertEqual((r['step'], r['agent'], r['goes_to']), ('attach', 'caesar', 'chat'))

    def test_a_long_recording_offers_only_the_recap(self):
        r = plan(kind='call', name='call.mp4', size=CHAT_MAX + 1)
        self.assertEqual([c['choice'] for c in r['choices']], ['recap'])
        with self.assertRaises(ValueError): plan(kind='call', name='call.mp4', size=CHAT_MAX + 1, choice='attach')
        self.assertEqual(plan(kind='call', name='call.mp4', size=RECAP_MEDIA_MAX, choice='recap')['step'], 'recap')

    def test_long_notes_offer_only_attach(self):
        r = plan(kind='call', name='transcript.vtt', size=RECAP_NOTES_MAX + 1)
        self.assertEqual([c['choice'] for c in r['choices']], ['attach'])
        with self.assertRaises(ValueError):
            plan(kind='call', name='transcript.vtt', size=RECAP_NOTES_MAX + 1, choice='recap')

    def test_too_large_for_both(self):
        with self.assertRaises(ValueError): plan(kind='call', name='call.mp4', size=RECAP_MEDIA_MAX + 1)
        with self.assertRaises(ValueError): plan(kind='call', name='notes.md', size=CHAT_MAX + 1)


class Decides_only(TestCase):
    def test_no_file_network_or_process_access(self):
        with open(attachments.__file__) as f:
            source = f.read()
        self.assertNotIn('import ', source)
        self.assertNotIn('open(', source)
