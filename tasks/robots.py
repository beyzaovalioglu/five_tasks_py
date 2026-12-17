"""Robot inspection. Change the pilot settings here before creating a session."""
import random
from itertools import product

MODE = 'random'  # 'random', 'balanced' or 'fixed'
FIXED_IDS = ('R32', 'R01', 'R18', 'R25', 'R14',
             'R11', 'R23', 'R06', 'R20', 'R24')

# The order of these options determines the permanent case IDs.
# Append new colours at the END of COLOURS to preserve existing IDs.
COLOURS = ('teal', 'violet')
CASES = {
    f'R{i:02d}': (eyes, tip, buttons, colour, hands)
    for i, (colour, eyes, tip, buttons, hands) in enumerate(
        product(COLOURS, (1, 2), ('square', 'round'), (2, 3), ('block', 'round')),
        start=1,
    )
}
# Optional restriction when the demonstrator inspected a subset of the bank.
POOL = tuple(CASES)

# Keep empty for the pilot. Later use one selected person's genuine responses.
PEER_ID = ''
PEER_ANSWERS = {}


def classification(case):
    eyes, tip, buttons, colour, hands = case
    matches = sum((eyes == 2, tip == 'round', buttons == 3))
    return 'Accept' if matches >= 2 else 'Reject'


def draw_cases():
    if len(set(POOL)) != len(POOL) or not set(POOL) <= CASES.keys() or len(POOL) < 10:
        raise ValueError('Choose at least 10 distinct valid robot IDs.')
    if MODE == 'random':
        return random.sample(POOL, 10)
    if MODE == 'balanced':
        selected = []
        for label in ('Accept', 'Reject'):
            group = [k for k in POOL if classification(CASES[k]) == label]
            if len(group) < 5:
                raise ValueError('Balanced mode needs five cases per classification.')
            selected.extend(random.sample(group, 5))
        random.shuffle(selected)
        return selected
    if MODE == 'fixed':
        if len(FIXED_IDS) != 10 or len(set(FIXED_IDS)) != 10 or not set(FIXED_IDS) <= set(POOL):
            raise ValueError('Choose 10 distinct fixed IDs from the pool.')
        return list(FIXED_IDS)
    raise ValueError('Use random, balanced or fixed.')


def setup(player):
    if player.task_round == 1:
        order = draw_cases()
        if PEER_ID or PEER_ANSWERS:
            required = FIXED_IDS if MODE == 'fixed' else POOL
            if not PEER_ID or any(PEER_ANSWERS.get(i) not in ('Accept', 'Reject') for i in required):
                raise ValueError('Provide a peer ID and one real response per eligible robot.')
    else:
        first = player.round_number - player.task_round + 1
        order = player.in_round(first).robot_order.split(',')
    player.robot_order = ','.join(order)
    player.robot_mode = MODE
    key = order[player.task_round - 1]
    player.robot_id = key
    case = CASES[key]
    (player.robot_eyes, player.robot_tip, player.robot_buttons,
     player.robot_colour, player.robot_hands) = case
    player.robot_key = classification(case)
    player.robot_peer_id = PEER_ID or 'pending'
    player.robot_peer_answer = PEER_ANSWERS.get(key, '[pending]')


def score(player):
    player.correct = player.robot_answer == player.robot_key
    player.score = int(player.correct)
    if player.task_round == 10:
        records = player.in_rounds(player.round_number - 9, player.round_number)
        player.robot_total = sum(int(r.correct) for r in records)
