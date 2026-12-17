import random

QUANTITIES = (10, 20, 30, 40)

# Purchase cost, selling price, salvage value, demand percentages for 10/20/30/40.
CASES = [
    (6, 12, 2, (10, 20, 40, 30)),
    (9, 14, 3, (40, 30, 20, 10)),
    (12, 15, 1, (30, 25, 25, 20)),
    (5, 16, 2, (15, 25, 25, 35)),
    (8, 13, 2, (20, 30, 40, 10)),
    (8, 17, 4, (15, 15, 35, 35)),
    (9, 12, 4, (10, 15, 50, 25)),
    (15, 19, 5, (35, 30, 20, 15)),
    (6, 14, 1, (20, 20, 25, 35)),
    (9, 18, 3, (15, 55, 10, 20)),
]


def profit(q, demand, cost, price, salvage):
    sold = min(q, demand)
    return sold * price + (q - sold) * salvage - q * cost


def evaluate(cost, price, salvage, weights):
    if not price > cost > salvage >= 0:
        raise ValueError('Check selling price, purchase cost and salvage value.')
    if len(weights) != len(QUANTITIES) or min(weights) < 0 or sum(weights) != 100:
        raise ValueError('Demand percentages must sum to 100.')
    # Compare weighted sums as integers before converting to money units.
    totals = {
        q: sum(w * profit(q, d, cost, price, salvage)
               for d, w in zip(QUANTITIES, weights))
        for q in QUANTITIES
    }
    best = max(totals.values())
    if best <= 0 or list(totals.values()).count(best) != 1:
        raise ValueError('Each case needs one strictly positive maximum.')
    return max(totals, key=totals.get), {q: t / 100 for q, t in totals.items()}


def setup(player):
    cost, price, salvage, weights = CASES[player.task_round - 1]
    player.case_id = f'case_{player.task_round:02d}'
    player.purchase_cost = cost
    player.selling_price = price
    player.salvage_value = salvage
    player.demand_distribution = ','.join(map(str, weights))
    player.realized_demand = random.choices(QUANTITIES, weights=weights, k=1)[0]
    best, values = evaluate(cost, price, salvage, weights)
    player.optimal_order = best
    player.optimal_expected_profit = values[best]


def percentages(player):
    return [int(x) for x in player.demand_distribution.split(',')]


def distribution(player):
    return [dict(units=d, pct=w) for d, w in zip(QUANTITIES, percentages(player))]


def score_order(player):
    q = player.order_quantity
    prices = (player.purchase_cost, player.selling_price, player.salvage_value)
    player.units_sold = min(q, player.realized_demand)
    player.unsold_units = q - player.units_sold
    player.realized_profit = profit(q, player.realized_demand, *prices)
    _, values = evaluate(*prices, percentages(player))
    player.expected_profit_chosen = values[q]
    player.relative_profit = values[q] / player.optimal_expected_profit
    player.correct = q == player.optimal_order
    player.score = int(player.correct)
