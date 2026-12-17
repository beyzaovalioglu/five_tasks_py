"""Pilot settings and scoring for the two-step decoder."""
import random

# Change these settings before creating a session.
SHOW_INTERMEDIATE = True
ACTIVE_RULES = ('easy', 'medium', 'hard')
INPUTS = (
    '3627', '5148', '2476', '8315', '4263',
    '7138', '6451', '3825', '5647', '6821',
)


def easy(s):
    # Reverse, then add one to each digit.
    step = s[::-1]
    final = ''.join(str(int(x) + 1) for x in step)
    return step, final


def medium(s):
    # Swap the ends, then add one to the middle two digits.
    step = s[3] + s[1] + s[2] + s[0]
    final = step[0] + str(int(step[1]) + 1) + str(int(step[2]) + 1) + step[3]
    return step, final


def hard(s):
    # Move the first digit to the end, then add one to even digits.
    step = s[1:] + s[0]
    final = ''.join(str(int(x) + 1) if int(x) % 2 == 0 else x for x in step)
    return step, final


RULES = {'easy': easy, 'medium': medium, 'hard': hard}


def four_digits(s):
    return len(s) == 4 and s.isascii() and s.isdigit()


def validate():
    if not ACTIVE_RULES or len(set(ACTIVE_RULES)) != len(ACTIVE_RULES):
        raise ValueError('Choose at least one rule and list each only once.')
    if len(INPUTS) != 10 or len(set(INPUTS)) != 10:
        raise ValueError('Use ten distinct transfer inputs.')
    for s in INPUTS:
        if len(s) != 4 or any(x not in '12345678' for x in s):
            raise ValueError(f'Use four digits from 1 to 8 in {s}.')
        for name in ACTIVE_RULES:
            step, final = RULES[name](s)
            if not four_digits(step) or not four_digits(final):
                raise ValueError(f'Invalid output for {name} on {s}.')


validate()


def setup(player):
    if player.task_round == 1:
        player.decode_rule = random.choice(ACTIVE_RULES)
    else:
        start = player.round_number - player.task_round + 1
        player.decode_rule = player.in_round(start).decode_rule
    player.decode_show_step = SHOW_INTERMEDIATE
    player.decode_input = INPUTS[player.task_round - 1]
    step, final = RULES[player.decode_rule](player.decode_input)
    player.decode_key_step = step
    player.decode_key_final = final


def score(player):
    player.decode_step_ok = player.decode_step == player.decode_key_step
    player.correct = player.decode_final == player.decode_key_final
    player.score = int(player.correct)
    if player.task_round == len(INPUTS):
        start = player.round_number - player.task_round + 1
        records = player.in_rounds(start, player.round_number)
        player.decode_total = sum(int(r.correct) for r in records)
        player.decode_step_total = sum(int(r.decode_step_ok) for r in records)
