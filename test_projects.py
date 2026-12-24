from unittest import TestCase
from projects import list_projects, project_page, new_chat, AGENT, STATES

YES = lambda: True
NOW = '2026-12-24T13:00'


def proj(id, name, state, status, updated, side='work', **more):
    return dict(id=id, side=side, name=name, state=state, status=status, updated=updated, **more)


def chat(id, project=None, updated='2026-12-24T09:00', side='work', agent=None, **more):
    return dict(id=id, side=side, agent=agent or AGENT[side], project=project, updated=updated, **more)


# The prototype's made-up projects.
PROJECTS = [
    proj('build', 'Treehouse build', 'active', 'Design being tested for a day', '2026-12-24T04:22',
         next_step='Freeze the design, then the build spec', who='Punch, Mo',
         decisions=['Five tabs stay', 'Pipeline and Portfolio come in the second build']),
    proj('mac', 'Mac reliability', 'waiting_on_you', 'Waiting on you', '2026-12-23T18:00',
         next_step='Someone logs in at home, or wait until Jan 6', who='Mo',
         decisions=['Add a second way in before the next trip']),
    proj('vault', 'Vault review', 'not_started', 'Starts Jan 7', '2026-12-20T10:00', who='Punch'),
    proj('canopy', 'Canopy roadmap', 'not_started', 'Not started', '2026-12-19T10:00', who='Mo'),
]
CHATS = [chat('c1', 'build', '2026-12-24T04:30', title='Design review and next round'),
         chat('c2', 'build', '2026-12-18T20:00', title='Home rules'),
         chat('c3', 'mac', '2026-12-23T19:00', title='Outage on Dec 23'),
         chat('main', None, '2026-12-24T08:00', title='Punch')]
HOME = [proj('gifts', 'Family gifts', 'active', 'Two ideas saved', '2026-12-22T10:00', side='personal')]
HOME_CHATS = [chat('h1', 'gifts', side='personal'), chat('hmain', None, side='personal')]


def run(fn, projects=PROJECTS, chats=CHATS, side='work', **more):
    args = dict(authorize=YES, read_projects=lambda s: list(projects), side=side, **more)
    if fn is not new_chat:
        args['read_chats'] = lambda s: list(chats)
    return fn(**args)


class Owner(TestCase):
    def test_readers_not_called_without_owner(self):
        calls = []
        reader = lambda s: calls.append(s) or []
        for answer in (False, None, 1, 'yes'):
            no = lambda: answer
            with self.assertRaises(PermissionError):
                list_projects(authorize=no, read_projects=reader, read_chats=reader, side='work')
            with self.assertRaises(PermissionError):
                project_page(authorize=no, read_projects=reader, read_chats=reader, side='work', project_id='build')
            with self.assertRaises(PermissionError):
                new_chat(authorize=no, read_projects=reader, side='work', project_id='build', now=NOW)
        self.assertEqual(calls, [])

    def test_readers_get_the_side_asked_for(self):
        calls = []
        list_projects(authorize=YES, read_projects=lambda s: calls.append(('p', s)) or [],
                      read_chats=lambda s: calls.append(('c', s)) or [], side='personal')
        self.assertEqual(calls, [('p', 'personal'), ('c', 'personal')])

    def test_bad_input(self):
        for side in ('all', 'both', None):
            with self.assertRaises(ValueError): run(list_projects, side=side)
        with self.assertRaises(ValueError): run(list_projects, projects=[proj('a', 'A', 'paused', '', NOW)])
        with self.assertRaises(ValueError): run(list_projects, projects=PROJECTS[:1] * 2)
        with self.assertRaises(ValueError): run(list_projects, chats=CHATS[:1] * 2)
        with self.assertRaises(ValueError): run(list_projects, chats=[chat('x', 'made_up')])


class Sides(TestCase):
    def test_project_from_the_other_side_is_refused(self):
        for fn, more in ((list_projects, {}), (project_page, dict(project_id='build')),
                         (new_chat, dict(project_id='build', now=NOW))):
            with self.assertRaises(ValueError): run(fn, projects=PROJECTS + HOME, **more)
            with self.assertRaises(ValueError): run(fn, projects=[dict(PROJECTS[0], side=None)], **more)

    def test_chat_from_the_other_side_is_refused(self):
        with self.assertRaises(ValueError): run(list_projects, chats=CHATS + HOME_CHATS[1:])
        with self.assertRaises(ValueError): run(list_projects, chats=[chat('x', 'build', agent='caesar')])
        with self.assertRaises(ValueError): run(project_page, chats=[chat('x', None, side='personal', agent='punch')],
                                                project_id='build')

    def test_a_chat_cannot_sit_in_the_other_sides_project(self):
        with self.assertRaises(ValueError):
            run(list_projects, projects=HOME, chats=[chat('x', 'build', side='personal')], side='personal')

    def test_each_side_gets_its_own_agent(self):
        self.assertEqual(run(project_page, project_id='build')['agent'], 'punch')
        self.assertEqual(run(project_page, HOME, HOME_CHATS, 'personal', project_id='gifts')['agent'], 'caesar')
        self.assertEqual(run(new_chat, HOME, side='personal', project_id='gifts', now=NOW)['agent'], 'caesar')

    def test_other_sides_project_cannot_be_opened(self):
        with self.assertRaises(LookupError): run(project_page, project_id='gifts')
        with self.assertRaises(LookupError): run(new_chat, project_id='gifts', now=NOW)


class List(TestCase):
    def test_counts_match_the_prototype(self):
        r = run(list_projects)
        self.assertEqual((r['open'], r['waiting_on_you']), (4, 1))  # "4 open · 1 waiting on you"

    def test_waiting_on_you_first_then_newest(self):
        r = run(list_projects, projects=list(reversed(PROJECTS)))
        self.assertEqual([p['id'] for p in r['projects']], ['mac', 'build', 'vault', 'canopy'])
        self.assertEqual([p['waiting_on_you'] for p in r['projects']], [True, False, False, False])
        self.assertEqual(r['projects'][1],
                         dict(id='build', name='Treehouse build', state='active', status='Design being tested for a day',
                              waiting_on_you=False, updated='2026-12-24T04:22', chats=2))

    def test_same_time_keeps_a_fixed_order(self):
        twins = [proj(i, i, 'active', '', NOW) for i in ('b', 'c', 'a')]
        self.assertEqual([p['id'] for p in run(list_projects, projects=twins, chats=[])['projects']], ['a', 'b', 'c'])

    def test_closed_projects_leave_the_list_and_the_count(self):
        closed = PROJECTS + [proj('old', 'Old one', 'closed', 'Finished', '2026-12-24T12:00')]
        r = run(list_projects, projects=closed)
        self.assertNotIn('old', [p['id'] for p in r['projects']])
        self.assertEqual(r['open'], 4)
        full = run(list_projects, projects=closed, include_closed=True)
        self.assertEqual([p['id'] for p in full['projects']][-1], 'old')
        self.assertEqual(full['open'], 4)

    def test_nothing_yet(self):
        self.assertEqual(run(list_projects, projects=[], chats=[]),
                         dict(projects=[], open=0, waiting_on_you=0, main_chats=[]))

    def test_states_are_the_listed_ones(self):
        self.assertEqual(STATES, ('waiting_on_you', 'active', 'not_started', 'closed'))


class Chats(TestCase):
    def test_grouped_per_project_and_apart_from_the_main_chat(self):
        r = run(list_projects)
        self.assertEqual({p['id']: p['chats'] for p in r['projects']}, dict(mac=1, build=2, vault=0, canopy=0))
        self.assertEqual([c['id'] for c in r['main_chats']], ['main'])

    def test_page_lists_only_its_own_chats_newest_first(self):
        page = run(project_page, chats=list(reversed(CHATS)), project_id='build')
        self.assertEqual(page['chats'], [dict(id='c1', title='Design review and next round', updated='2026-12-24T04:30'),
                                         dict(id='c2', title='Home rules', updated='2026-12-18T20:00')])
        self.assertEqual(run(project_page, project_id='vault')['chats'], [])

    def test_a_project_chat_never_shows_as_a_main_chat(self):
        r = run(list_projects)
        inside = {'c1', 'c2', 'c3'}
        self.assertFalse(inside & {c['id'] for c in r['main_chats']})

    def test_untitled_chat_gets_a_plain_name(self):
        page = run(project_page, chats=[chat('n', 'build')], project_id='build')
        self.assertEqual(page['chats'][0]['title'], 'New chat')

    def test_chat_contents_are_not_passed_on(self):
        page = run(project_page, chats=[chat('n', 'build', title='T', messages=['made-up line'])], project_id='build')
        self.assertEqual(set(page['chats'][0]), {'id', 'title', 'updated'})

    def test_closed_project_keeps_its_chats(self):
        closed = [dict(PROJECTS[0], state='closed')]
        self.assertEqual(len(run(project_page, projects=closed, chats=CHATS[:2], project_id='build')['chats']), 2)
        self.assertEqual(run(list_projects, projects=closed, chats=CHATS[:2])['projects'], [])


class Page(TestCase):
    def test_status_next_step_and_decisions(self):
        page = run(project_page, project_id='mac')
        self.assertEqual(page, dict(
            id='mac', side='work', agent='punch', name='Mac reliability', state='waiting_on_you',
            status='Waiting on you', next_step='Someone logs in at home, or wait until Jan 6',
            waiting_on_you=True, updated='2026-12-23T18:00', who='Mo',
            decisions=['Add a second way in before the next trip'],
            chats=[dict(id='c3', title='Outage on Dec 23', updated='2026-12-23T19:00')]))

    def test_decisions_keep_their_order_and_may_be_missing(self):
        self.assertEqual(run(project_page, project_id='build')['decisions'],
                         ['Five tabs stay', 'Pipeline and Portfolio come in the second build'])
        page = run(project_page, project_id='canopy')
        self.assertEqual((page['decisions'], page['next_step']), ([], None))

    def test_unknown_project(self):
        with self.assertRaises(LookupError): run(project_page, project_id='nope')


class NewChat(TestCase):
    def test_starts_empty_and_already_knows_the_project(self):
        c = run(new_chat, project_id='build', now=NOW)
        self.assertEqual(c, dict(project='build', side='work', agent='punch', title=None, updated=NOW, messages=[],
                                 knows=dict(name='Treehouse build', status='Design being tested for a day',
                                            next_step='Freeze the design, then the build spec',
                                            decisions=['Five tabs stay', 'Pipeline and Portfolio come in the second build'])))

    def test_title(self):
        self.assertEqual(run(new_chat, project_id='build', now=NOW, title='  Spec questions ')['title'], 'Spec questions')
        for bad in ('', '   ', 5):
            with self.assertRaises(ValueError): run(new_chat, project_id='build', now=NOW, title=bad)

    def test_not_in_a_closed_or_unknown_project(self):
        with self.assertRaises(ValueError):
            run(new_chat, projects=[dict(PROJECTS[0], state='closed')], project_id='build', now=NOW)
        with self.assertRaises(LookupError): run(new_chat, project_id='nope', now=NOW)

    def test_it_does_not_read_or_carry_other_chats(self):
        calls = []
        c = new_chat(authorize=YES, read_projects=lambda s: calls.append(s) or list(PROJECTS),
                     side='work', project_id='mac', now=NOW)
        self.assertEqual((calls, c['messages']), (['work'], []))

    def test_the_project_record_is_not_changed(self):
        import copy
        before = copy.deepcopy(PROJECTS)
        c = run(new_chat, project_id='build', now=NOW)
        c['knows']['decisions'].append('changed later')
        run(project_page, project_id='build')['decisions'].append('changed later')
        self.assertEqual(PROJECTS, before)
