import inspect
from unittest import TestCase
import offline_states
from offline_states import (state_of, refresh_line, queue_view, reconnect_plan, after_attempt, on_tap,
                            STATES, LABELS, REASONS, TAPS, STALE_MINUTES, UNCONFIRMED_HOURS, REFUSE)

YES = lambda: True
NOW = '2026-01-05T14:00'
# Made-up queue. Keys stand in for the random keys the phone would make; no contents are present at all.


def item(key='k1', agent='punch', created_at='2026-01-05T12:10', **more):
    return dict(dict(key=key, agent=agent, created_at=created_at, external=False, attempts=0,
                     last_attempt_at=None, receipt=None, due=None), **more)


QUEUE = [
    item('k1'),                                                                         # saved while offline
    item('k2', 'caesar', '2026-01-05T12:20'),                                           # saved while offline
    item('k3', attempts=1, last_attempt_at='2026-01-05T12:05', created_at='2026-01-05T12:04'),  # sent, no receipt
    item('k4', attempts=1, last_attempt_at='2026-01-05T11:00', created_at='2026-01-05T10:59', receipt='done'),
    item('k5', 'caesar', '2026-01-05T11:30', attempts=2, last_attempt_at='2026-01-05T11:40', receipt='failed'),
    item('k6', created_at='2026-01-05T12:30', external=True),                           # an outside action left waiting
]


def view(queue=QUEUE, now=NOW, online=False, last_refresh='2026-01-05T12:06', scope='all'):
    return queue_view(authorize=YES, read_queue=lambda: list(queue), now=now, online=online, last_refresh=last_refresh, scope=scope)


def plan(agent, queue=QUEUE, now=NOW):
    return reconnect_plan(authorize=YES, read_queue=lambda: list(queue), now=now, agent=agent)


class Owner(TestCase):
    def test_queue_not_read_without_owner(self):
        calls = []
        reader = lambda: calls.append(1) or []
        for answer in (False, None, 1, 'yes'):
            with self.assertRaises(PermissionError):
                queue_view(authorize=lambda: answer, read_queue=reader, now=NOW, online=True, last_refresh=None)
            with self.assertRaises(PermissionError):
                reconnect_plan(authorize=lambda: answer, read_queue=reader, now=NOW, agent='punch')
        self.assertEqual(calls, [])


class FourStates(TestCase):
    def test_exactly_four_states(self):
        self.assertEqual(STATES, ('saved_on_phone', 'sent', 'done', 'needs_attention'))
        self.assertEqual([LABELS[s] for s in STATES], ['Saved on your phone', 'Sent', 'Done', 'Needs attention'])

    def test_saved_on_phone_says_who_gets_it(self):
        self.assertEqual(state_of(QUEUE[0], now=NOW), dict(key='k1', agent='punch', state='saved_on_phone',
                         label='Saved on your phone. Punch gets it when the Mac is back', reason=None))
        self.assertIn('Caesar gets it', state_of(QUEUE[1], now=NOW)['label'])

    def test_sent_is_pending_until_a_receipt_says_done(self):
        self.assertEqual(state_of(QUEUE[2], now=NOW)['state'], 'sent')
        self.assertEqual(state_of(dict(QUEUE[2], receipt='done'), now=NOW)['state'], 'done')
        # Many attempts without a receipt are still not Done.
        self.assertEqual(state_of(dict(QUEUE[2], attempts=5), now=NOW)['state'], 'sent')

    def test_failed_or_conflict_needs_attention_with_the_reason(self):
        for receipt in ('failed', 'conflict'):
            s = state_of(dict(QUEUE[2], receipt=receipt), now=NOW)
            self.assertEqual((s['state'], s['reason'], s['label']), ('needs_attention', receipt, 'Needs attention'))

    def test_sent_with_no_receipt_for_a_day_needs_attention(self):
        sent = item(attempts=1, last_attempt_at='2026-01-04T14:01', created_at='2026-01-04T14:00')
        self.assertEqual(state_of(sent, now=NOW)['state'], 'sent')
        late = dict(sent, last_attempt_at='2026-01-04T14:00')
        self.assertEqual((state_of(late, now=NOW)['state'], state_of(late, now=NOW)['reason']), ('needs_attention', 'not_confirmed'))
        self.assertEqual(UNCONFIRMED_HOURS, 24)

    def test_a_reminder_whose_time_passed_while_offline_is_not_delivered_silently(self):
        s = state_of(item(due='2026-01-05T13:00'), now=NOW)
        self.assertEqual((s['state'], s['reason']), ('needs_attention', 'time_passed'))
        self.assertEqual(state_of(item(due='2026-01-05T18:00'), now=NOW)['state'], 'saved_on_phone')

    def test_every_reason_is_a_known_word_and_only_set_for_needs_attention(self):
        for i in QUEUE:
            s = state_of(i, now=NOW)
            self.assertIn(s['state'], STATES)
            self.assertEqual(s['reason'] is not None, s['state'] == 'needs_attention')
            if s['reason']:
                self.assertIn(s['reason'], REASONS)

    def test_bad_records_are_refused(self):
        for bad in (item(agent='mo'), item(receipt='ok'), item(attempts=-1), item(attempts='1'), item(created_at='noon')):
            with self.assertRaises(ValueError):
                state_of(bad, now=NOW)
        with self.assertRaises(ValueError):
            state_of(item(), now='now')

    def test_no_contents_are_needed_or_returned(self):
        self.assertEqual(set(state_of(QUEUE[0], now=NOW)), {'key', 'agent', 'state', 'label', 'reason'})


class OutsideActions(TestCase):
    def test_offline_an_outside_action_is_refused_not_queued(self):
        self.assertEqual(on_tap(external=True, online=False), 'refuse')
        self.assertEqual(on_tap(external=False, online=False), 'save_on_phone')
        self.assertEqual([on_tap(external=e, online=True) for e in (True, False)], ['send', 'send'])
        self.assertEqual(set(TAPS), {'send', 'save_on_phone', 'refuse'})
        self.assertIn('needs the Mac', REFUSE)

    def test_one_left_waiting_anyway_is_never_delivered_later(self):
        s = state_of(QUEUE[5], now=NOW)
        self.assertEqual((s['state'], s['reason']), ('needs_attention', 'do_it_again'))
        p = plan('punch')
        self.assertNotIn('k6', p['deliver'] + p['check'])
        self.assertIn(dict(key='k6', reason='do_it_again'), p['ask'])

    def test_one_already_attempted_is_only_ever_checked(self):
        tried = item('k7', external=True, attempts=1, last_attempt_at='2026-01-05T12:00', created_at='2026-01-05T11:59')
        self.assertEqual(state_of(tried, now=NOW)['state'], 'sent')
        p = plan('punch', queue=[tried])
        self.assertEqual((p['deliver'], p['check'], p['ask']), ([], ['k7'], []))

    def test_no_outside_action_is_ever_in_deliver_whatever_its_history(self):
        queue = []
        for n, (attempts, receipt) in enumerate([(0, None), (1, None), (3, None), (1, 'failed'), (1, 'conflict'), (1, 'done')]):
            queue.append(item('x%d' % n, external=True, attempts=attempts, receipt=receipt,
                              last_attempt_at='2026-01-05T12:00' if attempts else None))
        for now in (NOW, '2026-01-09T14:00'):
            self.assertEqual(plan('punch', queue=queue, now=now)['deliver'], [])


class Reconnect(TestCase):
    def test_saved_captures_are_delivered_once_with_their_own_key(self):
        self.assertEqual(plan('punch')['deliver'], ['k1'])
        self.assertEqual(plan('caesar')['deliver'], ['k2'])

    def test_each_agent_gets_only_its_own_keys(self):
        punch, caesar = plan('punch'), plan('caesar')
        mine = lambda p: set(p['deliver']) | set(p['check']) | {a['key'] for a in p['ask']}
        self.assertEqual(mine(punch), {'k1', 'k3', 'k6'})
        self.assertEqual(mine(caesar), {'k2', 'k5'})
        self.assertFalse(mine(punch) & mine(caesar))

    def test_attempted_without_receipt_is_checked_not_sent_again(self):
        p = plan('punch')
        self.assertEqual(p['check'], ['k3'])
        self.assertNotIn('k3', p['deliver'])

    def test_done_is_left_alone(self):
        p = plan('punch')
        self.assertNotIn('k4', p['deliver'] + p['check'] + [a['key'] for a in p['ask']])

    def test_failed_goes_to_taylor_not_back_out(self):
        p = plan('caesar')
        self.assertEqual(p['ask'], [dict(key='k5', reason='failed')])
        self.assertNotIn('k5', p['deliver'] + p['check'])

    def test_after_delivery_the_same_capture_is_not_delivered_again(self):
        sent = after_attempt(QUEUE[0], at='2026-01-05T14:01')
        self.assertEqual((sent['key'], sent['attempts'], sent['receipt']), ('k1', 1, None))
        again = plan('punch', queue=[sent] + QUEUE[1:], now='2026-01-05T14:02')
        self.assertNotIn('k1', again['deliver'])
        self.assertIn('k1', again['check'])
        done = after_attempt(sent, at='2026-01-05T14:03', receipt='done')
        final = plan('punch', queue=[done] + QUEUE[1:], now='2026-01-05T14:04')
        self.assertNotIn('k1', final['deliver'] + final['check'])

    def test_unconfirmed_for_a_day_is_checked_and_shown_to_him(self):
        old = item('k8', attempts=1, last_attempt_at='2026-01-03T09:00', created_at='2026-01-03T08:59')
        p = plan('punch', queue=[old])
        self.assertEqual((p['deliver'], p['check'], p['ask']), ([], ['k8'], [dict(key='k8', reason='not_confirmed')]))

    def test_oldest_first(self):
        queue = [item('b', created_at='2026-01-05T13:00'), item('a', created_at='2026-01-05T12:00'), item('c', created_at='2026-01-05T12:00')]
        self.assertEqual(plan('punch', queue=queue)['deliver'], ['a', 'c', 'b'])

    def test_the_same_key_twice_in_the_queue_is_refused(self):
        with self.assertRaises(ValueError):
            plan('punch', queue=[item('k1'), item('k1')])
        with self.assertRaises(ValueError):
            plan('mo')

    def test_the_plan_changes_nothing(self):
        before = [dict(i) for i in QUEUE]
        plan('punch'), plan('caesar'), view()
        self.assertEqual(QUEUE, before)


class Receipts(TestCase):
    def test_done_is_final(self):
        done = after_attempt(QUEUE[2], at='2026-01-05T14:01', receipt='done')
        self.assertEqual(after_attempt(done, at='2026-01-05T14:05', receipt='failed'), done)

    def test_a_check_that_learns_nothing_keeps_what_was_known(self):
        failed = after_attempt(QUEUE[2], at='2026-01-05T14:01', receipt='failed')
        later = after_attempt(failed, at='2026-01-05T14:05')
        self.assertEqual((later['receipt'], later['attempts'], later['last_attempt_at']), ('failed', 3, '2026-01-05T14:05'))

    def test_a_retry_after_failure_can_end_done_under_the_same_key(self):
        failed = after_attempt(QUEUE[2], at='2026-01-05T14:01', receipt='failed')
        done = after_attempt(failed, at='2026-01-05T14:06', receipt='done')
        self.assertEqual((done['key'], state_of(done, now='2026-01-05T14:07')['state']), ('k3', 'done'))

    def test_bad_receipt_or_time_is_refused_and_the_original_is_untouched(self):
        before = dict(QUEUE[2])
        with self.assertRaises(ValueError):
            after_attempt(QUEUE[2], at='2026-01-05T14:01', receipt='ok')
        with self.assertRaises(ValueError):
            after_attempt(QUEUE[2], at='later')
        after_attempt(QUEUE[2], at='2026-01-05T14:01', receipt='done')
        self.assertEqual(QUEUE[2], before)


class View(TestCase):
    def test_counts_by_state_and_done_rows_left_out(self):
        v = view()
        self.assertEqual(v['counts'], dict(saved_on_phone=2, sent=1, done=1, needs_attention=2))
        self.assertEqual([r['key'] for r in v['rows']], ['k5', 'k3', 'k1', 'k2', 'k6'])
        self.assertEqual(v['waiting'], '2 saved on your phone')

    def test_nothing_waiting_says_nothing(self):
        self.assertIsNone(view(queue=QUEUE[2:4])['waiting'])
        self.assertEqual(view(queue=[])['rows'], [])

    def test_scope_filters_by_agent(self):
        self.assertEqual({r['agent'] for r in view(scope='work')['rows']}, {'punch'})
        self.assertEqual([r['key'] for r in view(scope='personal')['rows']], ['k5', 'k2'])
        with self.assertRaises(ValueError):
            view(scope='everything')

    def test_view_carries_the_refresh_line(self):
        self.assertEqual(view()['refresh']['label'], 'Offline. Last updated 12:06 PM')


class Refresh(TestCase):
    def test_offline_shows_when_it_was_last_updated_and_is_marked_old(self):
        r = refresh_line('2026-01-05T12:06', now=NOW, online=False)
        self.assertEqual(r, dict(online=False, last_refresh='2026-01-05T12:06', minutes_old=114, stale=True,
                                 label='Offline. Last updated 12:06 PM'))

    def test_offline_is_old_even_a_minute_after_refresh(self):
        self.assertTrue(refresh_line('2026-01-05T13:59', now=NOW, online=False)['stale'])

    def test_online_and_fresh(self):
        r = refresh_line('2026-01-05T14:00', now=NOW, online=True)
        self.assertEqual((r['label'], r['stale'], r['minutes_old']), ('Updated just now', False, 0))
        r = refresh_line('2026-01-05T13:50', now=NOW, online=True)
        self.assertEqual((r['label'], r['stale']), ('Updated 1:50 PM', False))

    def test_online_but_not_refreshed_lately_is_marked_old(self):
        self.assertFalse(refresh_line('2026-01-05T13:46', now=NOW, online=True)['stale'])
        self.assertTrue(refresh_line('2026-01-05T13:45', now=NOW, online=True)['stale'])
        self.assertEqual(STALE_MINUTES, 15)

    def test_another_day_shows_the_date(self):
        self.assertEqual(refresh_line('2026-01-04T09:05', now=NOW, online=False)['label'], 'Offline. Last updated Jan 4, 9:05 AM')

    def test_never_refreshed_says_so(self):
        r = refresh_line(None, now=NOW, online=True)
        self.assertEqual((r['label'], r['stale'], r['minutes_old']), ('Not updated yet', True, None))

    def test_a_refresh_time_in_the_future_is_refused(self):
        with self.assertRaises(ValueError):
            refresh_line('2026-01-05T15:00', now=NOW, online=True)
        with self.assertRaises(ValueError):
            refresh_line('noon', now=NOW, online=True)


class Reach(TestCase):
    def test_module_reaches_nothing_outside_itself(self):
        source = inspect.getsource(offline_states)
        imports = [l.strip() for l in source.splitlines() if l.startswith(('import ', 'from '))]
        self.assertEqual(imports, ['from datetime import datetime'])
        for word in ('open(', 'socket', 'urllib', 'requests', 'subprocess', 'datetime.now', 'time.time'):
            self.assertNotIn(word, source)
        for name in ('queue_view', 'reconnect_plan', 'after_attempt', 'on_tap'):
            params = inspect.signature(getattr(offline_states, name)).parameters
            self.assertFalse([p for p in params if p.startswith('send')], name)
