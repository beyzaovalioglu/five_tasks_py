import random

from otree.api import *
import payment_rules
from catalog import TASK_NAMES
from . import robots, decoding, inventory, urns, knowledge


# Study settings shared across the five tasks. The assignment app chooses two tasks.
class C(BaseConstants):
    MPL_PRICES = [0, 1, 2, 3, 4]
    AVERAGE_INFO_CONDITION = 'exogenous'
    NAME_IN_URL = 'tasks'
    PLAYERS_PER_GROUP = None
    ROUNDS_PER_TASK = 10
    NUM_ROUNDS = 2 * ROUNDS_PER_TASK


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


# One Player record per participant per overall round. Only relevant fields are filled.
# Input = participant response. Stimulus = information shown. Key = scoring benchmark.
# Setup and Draw describe the case. Result and Payment are computed values.
# High includes Choice participants who obtained High for this particular task.
# Only the three own forecasts listed in FORECASTS can enter the prize lottery.
class Player(BasePlayer):

    # -----------------------------------------------------------------------
    # All five tasks | Round identifiers
    # -----------------------------------------------------------------------
    # Setup | Task key assigned to this round from participant.task_order.
    task = models.StringField()
    # Setup | First or second task for this participant (1 or 2).
    position = models.IntegerField()
    # Setup | Round within this task (1–10). Overall round 11 starts task 2.
    task_round = models.IntegerField()

    # -----------------------------------------------------------------------
    # Robot inspection | Cases and classifications (robots.py)
    # -----------------------------------------------------------------------
    # Setup | Ordered list of the ten case IDs, repeated on each robot record.
    robot_order = models.StringField()
    # Setup | How the cases were selected (random, balanced or fixed).
    robot_mode = models.StringField()
    # Setup | Identifier of this round's robot. Match peer answers by this ID.
    robot_id = models.StringField()
    # Stimulus | Number of eyes drawn on the robot.
    robot_eyes = models.IntegerField()
    # Stimulus | Shape of the antenna tip.
    robot_tip = models.StringField()
    # Stimulus | Number of buttons on the body.
    robot_buttons = models.IntegerField()
    # Stimulus | Body colour. Irrelevant to the current classification rule.
    robot_colour = models.StringField()
    # Stimulus | Hand shape. Irrelevant to the current classification rule.
    robot_hands = models.StringField()
    # Key | Accept or Reject according to the hidden inspection rule.
    robot_key = models.StringField()
    # Input | Participant's own classification. Compared with robot_key.
    robot_answer = models.StringField(choices=['Accept', 'Reject'])
    # Result | Correct classifications out of ten, saved on task round 10.
    robot_total = models.IntegerField()

    # -----------------------------------------------------------------------
    # Robot inspection | Example and estimates of the other inspector
    # -----------------------------------------------------------------------
    # Example | Pre-experiment inspector ID or a placeholder. Does not prove exposure.
    robot_peer_id = models.StringField()
    # Example | Inspector's recorded choice for this robot, shown only in High.
    robot_peer_answer = models.StringField()
    # Input | Endogenous High only. Estimated peer score (0–10) before round 1.
    robot_peer_before = models.IntegerField(
        min=0, max=10,
        label='How many of these 10 robots do you think the example participant classified correctly?',
    )
    # Input | Endogenous High only. Revised peer score (0–10) after round 5.
    robot_peer_after = models.IntegerField(
        min=0, max=10,
        label='How many of these 10 robots do you now think the example participant classified correctly?',
    )

    # -----------------------------------------------------------------------
    # Decoding | Hidden rule, messages and performance (decoding.py)
    # -----------------------------------------------------------------------
    # Setup | Rule drawn once and reused for this participant's ten messages.
    decode_rule = models.StringField()
    # Setup | Whether feedback reveals the correct intermediate sequence.
    decode_show_step = models.BooleanField()
    # Stimulus | Four-digit message shown to the participant.
    decode_input = models.StringField()
    # Key | Correct intermediate sequence under the assigned rule.
    decode_key_step = models.StringField()
    # Key | Correct final sequence used for the round score.
    decode_key_final = models.StringField()
    # Input | Participant's intermediate sequence. Recorded even if feedback hides it.
    decode_step = models.StringField(label='Your first step')
    # Input | Participant's final sequence. An exact match earns a score of 1.
    decode_final = models.StringField(label='Your final answer')
    # Result | True if the intermediate sequence matches decode_key_step.
    decode_step_ok = models.BooleanField()
    # Result | Correct final answers out of ten, saved on task round 10.
    decode_total = models.IntegerField()
    # Result | Correct first steps out of ten, saved on task round 10.
    decode_step_total = models.IntegerField()

    # -----------------------------------------------------------------------
    # Decoding | Estimates of the example participant's score
    # -----------------------------------------------------------------------
    # Input | Endogenous High only. Estimated peer score (0–10) before round 1.
    decode_peer_before = models.IntegerField(
        min=0, max=10,
        label='How many of 10 messages do you think the example participant solved correctly?',
    )
    # Input | Endogenous High only. Revised peer score (0–10) after round 5.
    decode_peer_after = models.IntegerField(
        min=0, max=10,
        label='How many of 10 messages do you now think the example participant solved correctly?',
    )

    # -----------------------------------------------------------------------
    # Inventory | Case information and order (inventory.py)
    # -----------------------------------------------------------------------
    # Setup | Identifier of this round's demand and price scenario.
    case_id = models.StringField()
    # Stimulus | Cost paid for each unit ordered.
    purchase_cost = models.IntegerField()
    # Stimulus | Revenue for each unit sold.
    selling_price = models.IntegerField()
    # Stimulus | Amount recovered for each unsold unit.
    salvage_value = models.IntegerField()
    # Stimulus | Demand probabilities in percent, in inventory.QUANTITIES order.
    demand_distribution = models.StringField()
    # Input | Number of units the participant orders before seeing realized demand.
    order_quantity = models.IntegerField(
        choices=list(inventory.QUANTITIES), widget=widgets.RadioSelect,
        label='How many units maximize expected profit?',
    )

    # -----------------------------------------------------------------------
    # Inventory | Realized outcomes shown after the order
    # -----------------------------------------------------------------------
    # Draw | Demand sampled at setup and hidden until feedback.
    realized_demand = models.IntegerField()
    # Result | Smaller of the order quantity and realized demand.
    units_sold = models.IntegerField()
    # Result | Units ordered minus units sold.
    unsold_units = models.IntegerField()
    # Result | Sales plus salvage minus purchase costs, used for feedback.
    realized_profit = models.IntegerField()

    # -----------------------------------------------------------------------
    # Inventory | Expected profit and performance
    # -----------------------------------------------------------------------
    # Result | Expected profit of the chosen order across all possible demands.
    expected_profit_chosen = models.FloatField()
    # Key | Quantity that maximizes expected profit before the demand draw.
    optimal_order = models.IntegerField()
    # Key | Expected profit at that optimal order.
    optimal_expected_profit = models.FloatField()
    # Result | Chosen expected profit divided by the maximum. Can be negative.
    relative_profit = models.FloatField()
    # Result | Optimal orders out of ten, saved on task round 10.
    inventory_total = models.IntegerField()
    # Result | Mean of the ten relative_profit values, saved on task round 10.
    inventory_mean_relative = models.FloatField()

    # -----------------------------------------------------------------------
    # All five tasks | Multiple price list (MPL) and access to examples
    # -----------------------------------------------------------------------
    # Prices follow C.MPL_PRICES. Choices are saved on task round 1 when the MPL appears.
    # Input | Example or No example at the first price (currently 0 points).
    row_1 = models.StringField(choices=['Example', 'No example'])
    # Input | Choice at the second price (currently 1 point).
    row_2 = models.StringField(choices=['Example', 'No example'])
    # Input | Choice at the third price (currently 2 points).
    row_3 = models.StringField(choices=['Example', 'No example'])
    # Input | Choice at the fourth price (currently 3 points).
    row_4 = models.StringField(choices=['Example', 'No example'])
    # Input | Choice at the fifth price (currently 4 points).
    row_5 = models.StringField(choices=['Example', 'No example'])
    # Draw | Choice treatment only. Binding row number from 1 to 5.
    selected_row = models.IntegerField()
    # Draw | Price of that row, even when the participant declines.
    selected_price = models.IntegerField()
    # Setup | Actual High or Low access for this task. Read it from block_start(player).
    learning_level = models.StringField()
    # Result | Binding price if Choice buys the example. Otherwise zero.
    demo_cost = models.IntegerField(initial=0)

    # -----------------------------------------------------------------------
    # All five tasks | Payment records on overall rounds 10 and 20
    # -----------------------------------------------------------------------
    # Both records are finalized after round 20. Only one bonus type can pay per task.
    # Draw | Selected task round (1–10). Empty when a forecast is selected.
    paid_round = models.IntegerField()
    # Draw | Selected own-forecast field name. Empty when a decision is selected.
    paid_belief = models.StringField()
    # Payment | Value of the chosen forecast in points for urns or percent elsewhere.
    paid_forecast = models.FloatField()
    # Payment | Actual score in the round the chosen forecast refers to.
    forecast_target_score = models.FloatField()
    # Payment | Score of the chosen decision, before conversion into a bonus.
    paid_round_score = models.FloatField()
    # Payment | Selected urn score or the correct-decision prize times the binary score.
    decision_bonus = models.CurrencyField()
    # Payment | Fixed forecast prize if the lottery succeeds, otherwise zero.
    belief_bonus = models.CurrencyField()
    # Payment | Base amount credited once for this task.
    payment_endowment = models.CurrencyField()
    # Payment | Cost copied from this task's first round and deducted once.
    payment_cost = models.CurrencyField()

    # -----------------------------------------------------------------------
    # Shared round outcomes | Separate from the payment draw
    # -----------------------------------------------------------------------
    # Result | Knowledge, Inventory, Decoding and Robots only. True for a correct choice.
    correct = models.BooleanField()
    # Result | All tasks. Continuous accuracy points for urns, otherwise 0 or 1.
    score = models.FloatField()

    # -----------------------------------------------------------------------
    # Two urns | Participant's own problem (urns.py)
    # -----------------------------------------------------------------------
    # Stimulus | Number of red balls in the left, red-majority urn.
    left_red = models.IntegerField()
    # Stimulus | Number of red balls in the right, blue-majority urn.
    right_red = models.IntegerField()
    # Draw | True if the left urn generated the ball. The current score uses posterior.
    source_left = models.BooleanField()
    # Stimulus | Observed colour of the drawn ball.
    ball = models.StringField()
    # Key | Bayesian probability of the left urn given the draw, on a 0–1 scale.
    posterior = models.FloatField()
    # Input | Participant's probability of the left urn, on a 0–100 scale.
    probability_left = models.FloatField(min=0, max=100, label='Probability that your ball came from the left (red-majority) urn, in percent')

    # -----------------------------------------------------------------------
    # Two urns | Endogenous High example
    # -----------------------------------------------------------------------
    # Input | Estimated red count (6–10) in the other person's left urn each round.
    example_left_red_guess = models.IntegerField(
        min=6,
        max=10,
        label=(
            'How many of the 10 balls do you think were red '
            'in the example participant’s red-majority urn?'
        ),
    )

    # -----------------------------------------------------------------------
    # General knowledge | Endogenous High example
    # -----------------------------------------------------------------------
    # Input | Peer score estimate (0–10), once before seeing the first answer.
    example_total_correct_guess = models.IntegerField(
        min=0,
        max=10,
        label=(
            'How many of the 10 general-knowledge questions '
            'do you think the example participant answered correctly?'
        ),
    )

    # -----------------------------------------------------------------------
    # General knowledge | Question bank and participant's answer (knowledge.py)
    # -----------------------------------------------------------------------
    # Setup | Question identifier from tasks/data/knowledge.csv.
    item_id = models.StringField()
    # Setup | True when an empty question uses the practice prompt.
    practice_item = models.BooleanField()
    # Stimulus | Question or practice prompt displayed this round.
    question_text = models.StringField()
    # Key | Correct option letter, A through D.
    answer_key = models.StringField()
    # Stimulus | Text displayed for option A.
    option_a = models.StringField()
    # Stimulus | Text displayed for option B.
    option_b = models.StringField()
    # Stimulus | Text displayed for option C.
    option_c = models.StringField()
    # Stimulus | Text displayed for option D.
    option_d = models.StringField()
    # Input | Letter selected by the participant. Compared with answer_key.
    knowledge_answer = models.StringField(widget=widgets.RadioSelect)

    # -----------------------------------------------------------------------
    # All five tasks | Own performance predictions eligible for payment
    # -----------------------------------------------------------------------
    # Urns use points. The other tasks use the probability of a correct answer in percent.
    # Input | Before round 1, forecast own performance in round 5.
    initial_r5 = models.FloatField(min=0, label='Prediction for round 5')
    # Input | Before round 1, forecast own performance in round 10.
    initial_r10 = models.FloatField(min=0, label='Prediction for round 10')
    # Input | After round 5 feedback, revise the forecast for round 10.
    updated_r10 = models.FloatField(min=0, label='Updated prediction for round 10')


# All tasks | Own forecasts use accuracy points for urns and percent for the other four tasks.
def forecast_limit(player):
    return payment_rules.URN_MAX if player.task == 'urns' else 100


# oTree applies the same maximum to all three own forecasts.
initial_r5_max = initial_r10_max = updated_r10_max = forecast_limit


# Knowledge | Pair each stored letter with the text displayed beside its radio button.
def knowledge_answer_choices(player):
    return [(key, getattr(player, 'option_' + key.lower())) for key in knowledge.OPTIONS]



# All tasks | Prepare each round using the task order already drawn in assignment.
# block is 0 or 1. offset runs from 0 to 9 within each task.
def creating_session(subsession):
    block, offset = divmod(subsession.round_number - 1, C.ROUNDS_PER_TASK)
    for player in subsession.get_players():
        player.task = player.participant.task_order[block]
        player.position = block + 1
        player.task_round = offset + 1
        if offset == 0 and player.participant.treatment != 'choice':
            player.learning_level = player.participant.treatment
        if player.task == 'urns':
            urns.setup(player)
        elif player.task == 'knowledge':
            knowledge.setup(player)
        elif player.task == 'inventory':
            inventory.setup(player)
        elif player.task == 'decoding':
            decoding.setup(player)
        elif player.task == 'robots':
            robots.setup(player)
        else:
            raise ValueError(f'Unknown task: {player.task}')


# All tasks | Show the appropriate instructions once at the start of each task.
class Instructions(Page):
    @staticmethod
    def is_displayed(player):
        return player.task_round == 1


# All tasks | Everyone answers the first MPL. Only Choice repeats it for task 2.
def requires_mpl(player):
    return player.task_round == 1 and (
        player.position == 1 or player.participant.treatment == 'choice'
    )


# All tasks | Retrieve overall round 1 or 11 to read the current task’s learning level.
def block_start(player):
    return player.in_round(player.round_number - player.task_round + 1)


# All tasks | Show prices, enforce a single switch and implement the Choice draw.
class MPL(Page):
    form_model = 'player'
    form_fields = ['row_1', 'row_2', 'row_3', 'row_4', 'row_5']
    is_displayed = staticmethod(requires_mpl)

    @staticmethod
    def vars_for_template(player):
        rows = [dict(field=f'row_{i}', price=price)
                for i, price in enumerate(C.MPL_PRICES, start=1)]
        return dict(rows=rows, average_info=player.participant.condition == C.AVERAGE_INFO_CONDITION)

    @staticmethod
    def error_message(player, values):
        declined = False
        for field in MPL.form_fields:
            if values[field] == 'No example':
                declined = True
            elif declined and values[field] == 'Example':
                return 'After choosing no example, you cannot go back to example for a higher price.'

    @staticmethod
    def before_next_page(player, timeout_happened):
        if player.participant.treatment == 'choice':
            player.selected_row = random.randint(1, len(C.MPL_PRICES))
            player.selected_price = C.MPL_PRICES[player.selected_row - 1]
            buy = getattr(player, f'row_{player.selected_row}') == 'Example'
            player.learning_level = 'high' if buy else 'low'
            player.demo_cost = player.selected_price if buy else 0


# All tasks | Show the learning environment after any binding MPL draw.
class TreatmentReveal(Page):
    @staticmethod
    def is_displayed(player):
        return player.task_round == 1

# Decoding | Controls both peer-score questions in the shared belief forms.
def ask_decoder_peer(player):
    return (
        player.task == 'decoding'
        and player.participant.condition == 'endogenous'
        and block_start(player).learning_level == 'high'
    )

# Robots | Controls both peer-score questions in the shared belief forms.
def ask_robot_peer(player):
    return (
        player.task == 'robots'
        and player.participant.condition == 'endogenous'
        and block_start(player).learning_level == 'high'
    )

# All tasks | Two own predictions plus a peer estimate when indicated below.
class InitialBeliefs(Page):
    template_name = 'tasks/Beliefs.html'
    form_model = 'player'

    @staticmethod
    def get_form_fields(player):
        fields = ['initial_r5', 'initial_r10']
        if ask_decoder_peer(player):
            fields.append('decode_peer_before')
        if ask_robot_peer(player):
            fields.append('robot_peer_before')
        return fields

    @staticmethod
    def is_displayed(player):
        return player.task_round == 1


# Robots | Submit Accept or Reject. robots.score updates correctness and performance.
class RobotDecision(Page):
    form_model = 'player'
    form_fields = ['robot_answer']

    @staticmethod
    def is_displayed(player):
        return player.task == 'robots'

    @staticmethod
    def before_next_page(player, timeout_happened):
        robots.score(player)

# Endogenous High | Urns combine the example and estimate every round.
# Knowledge asks for the total once before the first example answer.
class ExampleEstimate(Page):
    form_model = 'player'

    @staticmethod
    def is_displayed(player):
        if player.participant.condition != 'endogenous':
            return False

        if block_start(player).learning_level != 'high':
            return False

        if player.task == 'knowledge':
            return player.task_round == 1

        return player.task == 'urns'

    @staticmethod
    def get_form_fields(player):
        if player.task == 'knowledge':
            return ['example_total_correct_guess']

        return ['example_left_red_guess']

# High only | Shared example page before the decision. Endogenous urns use ExampleEstimate.
class Example(Page):
    @staticmethod
    def is_displayed(player):
        # Endogenous urn examples are already shown with the composition estimate.
        if player.task == 'urns' and player.participant.condition == 'endogenous':
            return False
        return block_start(player).learning_level == 'high'

    @staticmethod
    def vars_for_template(player):
        return dict(task_name=TASK_NAMES[player.task])


# Decoding | Validate both strings and score the final message separately from step 1.
class DecodingDecision(Page):
    form_model = 'player'
    form_fields = ['decode_step', 'decode_final']

    @staticmethod
    def is_displayed(player):
        return player.task == 'decoding'

    @staticmethod
    def error_message(player, values):
        if not all(decoding.four_digits(v) for v in values.values()):
            return 'Enter exactly four digits in each box, without spaces.'

    @staticmethod
    def before_next_page(player, timeout_happened):
        decoding.score(player)

# Inventory | Convert the demand probabilities into table rows and score the order.
class InventoryDecision(Page):
    form_model = 'player'
    form_fields = ['order_quantity']

    @staticmethod
    def is_displayed(player):
        return player.task == 'inventory'

    @staticmethod
    def vars_for_template(player):
        return dict(distribution=inventory.distribution(player))

    @staticmethod
    def before_next_page(player, timeout_happened):
        inventory.score_order(player)
        if player.task_round == C.ROUNDS_PER_TASK:
            start = player.round_number - C.ROUNDS_PER_TASK + 1
            records = player.in_rounds(start, player.round_number)
            player.inventory_total = sum(int(r.correct) for r in records)
            player.inventory_mean_relative = (
                sum(r.relative_profit for r in records) / len(records)
            )

# Urns | Draw the participant’s own jars and score the report against the Bayesian posterior.
class UrnDecision(Page):
    form_model = 'player'
    form_fields = ['probability_left']

    @staticmethod
    def is_displayed(player):
        return player.task == 'urns'

    @staticmethod
    def vars_for_template(player):
        return dict(
            jars=[
                urns.diagram('Left · red majority', player.left_red),
                urns.diagram('Right · blue majority', player.right_red),
            ],
        )

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.score = payment_rules.urn_score(
            player.probability_left, player.posterior
        )



# Knowledge | Compare the selected letter with this question’s answer key.
class KnowledgeDecision(Page):
    form_model = 'player'
    form_fields = ['knowledge_answer']

    @staticmethod
    def is_displayed(player):
        return player.task == 'knowledge'

    @staticmethod
    def before_next_page(player, timeout_happened):
        player.correct = player.knowledge_answer == player.answer_key
        player.score = int(player.correct)


# Own forecast field -> (report round, target round, display label). Peer estimates are excluded.
FORECASTS = {
    'initial_r5': (1, 5, 'Initial forecast for round 5'),
    'initial_r10': (1, 10, 'Initial forecast for round 10'),
    'updated_r10': (5, 10, 'Updated forecast for round 10'),
}


# All tasks | Draw one item from one task. The caller supplies exactly ten round records.
def settle_task(rounds):
    last = rounds[-1]

    # If payment for this task was already calculated, keep the original draw.
    if last.field_maybe_none('payment_endowment') is not None:
        return

    # Ten round decisions and three belief reports give thirteen tickets.
    beliefs = list(FORECASTS)
    number_of_rounds = len(rounds)
    ticket = random.randint(1, number_of_rounds + len(beliefs))

    last.decision_bonus = 0
    last.belief_bonus = 0

    if ticket <= number_of_rounds:
        # Tickets 1–10 pay the decision in that round.
        decision = rounds[ticket - 1]
        last.paid_round = decision.task_round
        last.paid_round_score = decision.score

        if decision.task == 'urns':
            last.decision_bonus = decision.score
        else:
            last.decision_bonus = payment_rules.CORRECT_DECISION * decision.score

    else:
        # Tickets 11–13 pay one of the three belief reports.
        belief = beliefs[ticket - number_of_rounds - 1]
        reported_in, target_round, _ = FORECASTS[belief]

        report = getattr(rounds[reported_in - 1], belief)
        target_score = rounds[target_round - 1].score

        last.paid_belief = belief
        last.paid_forecast = report
        last.forecast_target_score = target_score
        # Forecast accuracy sets the chance of receiving the fixed prize.
        win_probability = payment_rules.forecast_win_probability(
            report, target_score, last.task == 'urns'
        )

        if random.random() < win_probability:
            last.belief_bonus = payment_rules.MAX_FORECAST_BONUS
        else:
            last.belief_bonus = 0

    last.payment_endowment = payment_rules.ENDOWMENT
    last.payment_cost = rounds[0].demo_cost
    # payoff is an oTree field. It contributes to participant.payoff automatically.
    last.payoff = (
        last.payment_endowment
        + last.decision_bonus
        + last.belief_bonus
        - last.payment_cost
    )

# All tasks | Show the current result. Only the final submission settles both tasks.
class Feedback(Page):
    @staticmethod
    def vars_for_template(player):
        if player.task == 'urns':
            # Convert the stored probability to a percentage for Feedback.html.
            return dict(posterior_pct=round(100 * player.posterior, 2))
        if player.task == "knowledge":
            # Look up the chosen answer text using the stored letter.
            return dict(answer_text=dict(knowledge_answer_choices(player))[player.knowledge_answer])
        return {}

    @staticmethod
    def before_next_page(player, timeout_happened):
        if player.round_number == C.NUM_ROUNDS:
            records = player.in_all_rounds()
            settle_task(records[:C.ROUNDS_PER_TASK])
            settle_task(records[C.ROUNDS_PER_TASK:])


# All tasks | After task round 5, collect the revised own forecast and any peer update.
class UpdatedBelief(Page):
    template_name = 'tasks/Beliefs.html'
    form_model = 'player'

    @staticmethod
    def get_form_fields(player):
        fields = ['updated_r10']
        if ask_decoder_peer(player):
            fields.append('decode_peer_after')
        if ask_robot_peer(player):
            fields.append('robot_peer_after')
        return fields

    @staticmethod
    def is_displayed(player):
        return player.task_round == 5


# All tasks | Build one payment row per task, only at the end of overall round 20.
class Summary(Page):
    @staticmethod
    def is_displayed(player):
        return player.round_number == C.NUM_ROUNDS

    @staticmethod
    def vars_for_template(player):
        rows = []

        for last in [player.in_round(C.ROUNDS_PER_TASK), player]:
            start = last.round_number - C.ROUNDS_PER_TASK + 1
            records = player.in_rounds(start, last.round_number)

            paid_round = last.field_maybe_none('paid_round')
            paid_belief = last.field_maybe_none('paid_belief')

            rows.append(dict(
                name=TASK_NAMES[last.task],
                result=last,
                unit=' points' if last.task == 'urns' else '%',
                first=records[0],
                fifth=records[4],
                paid_decision=paid_round is not None,
                forecast=FORECASTS[paid_belief][2] if paid_belief else '',
            ))

        return dict(rows=rows, total=player.participant.payoff)


# All tasks | oTree checks these pages in order each round. is_displayed skips unrelated pages.
page_sequence = [
    Instructions,
    MPL,
    TreatmentReveal,
    InitialBeliefs,
    ExampleEstimate,
    Example,
    DecodingDecision,
    InventoryDecision,
    UrnDecision,
    KnowledgeDecision,
    RobotDecision,
    Feedback,
    UpdatedBelief,
    Summary,
]