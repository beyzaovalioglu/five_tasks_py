from otree.api import Bot, SubmissionMustFail
from . import DecodingDecision, DecodingExample
from . import InventoryDecision
from . import (Instructions, MPL, TreatmentReveal, InitialBeliefs, UrnDecision,
               KnowledgeDecision, RobotDecision, Feedback, UpdatedBelief, Summary, Example, ExampleEstimate
            )
import payment_rules

class PlayerBot(Bot):
    def play_round(self):
        p = self.player
        block, offset = divmod(p.round_number - 1, 10)
        arm = p.participant.treatment
        high = arm == 'high' or (arm == 'choice' and block == 0)
        assert p.task == p.participant.task_order[block] and p.task_round == offset + 1
        is_urn = p.task == 'urns'
        if offset == 0:
            yield Instructions
            if block == 0 or arm == 'choice':
                assert ('from an average performer' in self.html) == (p.participant.condition == 'exogenous')
                selection = 'Example' if block == 0 else 'No example'
                yield MPL, {f'row_{i}': selection for i in range(1, 6)}
            yield TreatmentReveal
            yield SubmissionMustFail(InitialBeliefs, {'initial_r5': 3 if is_urn else 101, 'initial_r10': 1})
            initial = dict(initial_r5=1.4 if is_urn else 50, initial_r10=1.8 if is_urn else 70)
            if p.task == 'decoding' and high and p.participant.condition == 'endogenous':
                initial['decode_peer_before'] = 5
            if p.task == 'robots' and high and p.participant.condition == 'endogenous':
                initial['robot_peer_before'] = 5
            yield InitialBeliefs, initial
        endogenous = p.participant.condition == 'endogenous'
        if high and endogenous and p.task == 'knowledge' and offset == 0:
            assert '[answer pending]' not in self.html and '[total pending]' not in self.html
            yield ExampleEstimate, dict(example_total_correct_guess=6)
        if high and p.task == 'decoding':
            assert 'data-decoder-example=' in self.html
            assert ('close to the task average' in self.html) == (not endogenous)
            yield Example
        elif high:
            assert 'Pre-experiment example' in self.html
            if is_urn:
                assert '[prediction pending]' in self.html
                assert ('Example left urn:' in self.html) == (not endogenous)
                assert ('Example right urn:' in self.html) == (not endogenous)
            elif p.task == 'knowledge':
                assert '[answer pending]' in self.html
                assert ('[total pending]' in self.html) == (not endogenous)
            elif p.task == 'inventory':
                assert '[order pending]' in self.html
                assert '[demand pending]' in self.html
                assert '[profit pending]' in self.html
                assert ('[distribution pending]' in self.html) == (not endogenous)
            elif p.task == 'robots':
                assert 'data-robot-example=' in self.html
                assert ('close to the task average' in self.html) == (not endogenous)
                assert p.robot_peer_answer in self.html
            if is_urn and endogenous:
                yield ExampleEstimate, dict(example_left_red_guess=7)
            else:
                yield Example
        assert 'Pre-experiment example' not in self.html
        assert 'pending]' not in self.html
        if is_urn:
            assert self.html.count('<circle ') == 20
            fields = dict(probability_left=50)
            yield SubmissionMustFail(UrnDecision, dict(fields, probability_left=101))
            yield UrnDecision, fields
            assert 'Accuracy score' in self.html
        elif p.task == 'knowledge':
            yield KnowledgeDecision, dict(knowledge_answer='B' if offset == 0 else 'A')
        elif p.task == 'decoding':
            assert 'data-decoder-example=' not in self.html
            assert p.decode_rule == p.in_round(p.round_number - offset).decode_rule
            if offset == 0:
                yield SubmissionMustFail(DecodingDecision, dict(decode_step='123', decode_final='1234'))
            yield DecodingDecision, dict(decode_step=p.decode_key_step, decode_final=p.decode_key_final)
            assert ('data-first-step=' in self.html) == p.decode_show_step
            assert 'Correct final answer' in self.html
        elif p.task == 'inventory':
            assert 'Customer demand' in self.html
            if offset == 0:
                yield SubmissionMustFail(InventoryDecision, dict(order_quantity=25))
            yield InventoryDecision, dict(order_quantity=p.optimal_order)
            assert 'Realized profit' in self.html
        elif p.task == 'robots':
            assert 'data-robot-example=' not in self.html
            assert 'data-robot="inspection"' in self.html
            ids = p.robot_order.split(',')
            assert len(ids) == len(set(ids)) == 10
            assert p.robot_id == ids[offset]
            assert p.robot_order == p.in_round(p.round_number - offset).robot_order
            yield RobotDecision, dict(robot_answer=p.robot_key)
            assert 'data-robot-feedback=' in self.html
            assert 'Correct classification' in self.html
        # Release the cached player before Feedback records the payment draws.
        del p
        yield Feedback
        if offset == 9 and self.player.task == 'robots':
            assert self.player.robot_total == 10
        if offset == 9 and self.player.task == 'inventory':
            assert self.player.inventory_total == 10
            assert self.player.inventory_mean_relative == 1
        if offset == 9 and self.player.task == 'decoding':
            assert self.player.decode_total == 10
            assert self.player.decode_step_total == 10
        if offset == 4:
            updated = dict(updated_r10=1.7 if is_urn else 80)
            if self.player.task == 'decoding' and high and endogenous:
                updated['decode_peer_after'] = 6
            if self.player.task == 'robots' and high and endogenous:
                updated['robot_peer_after'] = 5
            yield UpdatedBelief, updated
        if self.round_number == 20:
            for last in [self.player.in_round(10), self.player]:
                paid_decision = last.field_maybe_none('paid_round') is not None
                paid_belief = last.field_maybe_none('paid_belief') is not None
                assert paid_decision != paid_belief
                if paid_belief:
                    assert last.belief_bonus in (0, payment_rules.MAX_FORECAST_BONUS)
            assert (
                self.html.count('Selected decision:')
                + self.html.count('Selected forecast:')
            ) == 2
            yield Summary
