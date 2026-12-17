# Learning from another participant’s decisions

Each participant completes **two of five tasks**, with **ten rounds per task**. Across those rounds, the participant makes decisions, receives feedback and predicts their own future performance. After both tasks, one item from each task is selected for payment.

> **Pilot status · December 2026**\
> The demo uses hypothetical points. The example pages show where recorded work from the pre-experiment will appear. The demo can illustrate timing, decisions, scoring and payment. [Try the demo](#try-the-demo) · [Study design](#study-design) · [Five tasks](#five-tasks) · [Beliefs](#beliefs) · [Payment](#payment) · [Decisions for review](#decisions-for-review) · [Code and data](#code-and-data)

## Try the demo {#try-the-demo}

### For a meeting

If you just downloaded the project, expand **Run a local copy** below. If the server is already running, open [the local oTree site](http://localhost:8000/) on that computer. If someone else is hosting the demo, use the link they provide.

1.  Open **Demo**. Select **Meeting demo — task previews and random assignment** if available. Otherwise select **Five-task study — random assignment**.
2.  Scroll to **Single-use links**. Open each participant link in a separate tab. In a randomized session, the welcome page identifies the two assigned tasks.
3.  To review the learning experience, complete the instructions, price list and predictions, then follow one round through feedback. Continue through round 5 to see belief updating. The payment summary appears after all 20 rounds.

**Optional meeting configuration.** The following map applies only to `meeting_demo`. The standard `click_demo` randomizes every participant. If only the standard configuration appears, the numbered shortcuts below are unavailable.

| First task         | Exogenous High | Endogenous High |
|--------------------|----------------|-----------------|
| Two urns           | P1             | P6              |
| General knowledge  | P2             | P7              |
| Inventory ordering | P3             | P8              |
| Decoding           | P4             | P9              |
| Robot inspection   | P5             | P10             |

P11–P15 use the regular random assignment in the meeting configuration. Each preview still runs two tasks. The table identifies the one that opens first.

**Suggested comparison.** Open P5 and P10 side by side. In P5, look for the statement about the other inspector’s performance. In P10, look for the question asking the participant to predict that inspector’s score. The sampled robots may differ across links. Compare the information and timing, rather than the difficulty of individual robots.

<details>

<summary><strong>Run a local copy on macOS, Linux or Windows</strong></summary>

Download the repository from GitHub using **Code → Download ZIP**, extract it, and open a terminal in the folder containing `settings.py` and `requirements.txt`. The project uses Python and pins oTree 6.0.17. A separate virtual environment keeps its packages isolated.

**macOS or Linux**

``` bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
otree devserver
```

**Windows PowerShell**

``` powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
otree devserver
```

Open the local address printed in the terminal. Stop the server with Control+C. For subsequent runs, activate the same environment and run `otree devserver`. Use a fresh demo session after changing case banks or assignment settings. Keep existing research data separate from development copies.

</details>

## Study design {#study-design}

Three decisions determine a participant’s experience.

| Decision | What the regular demo does | What stays fixed |
|------------------------|------------------------|------------------------|
| Which tasks? | Draw two distinct tasks in random order. Each of the 20 ordered pairs has probability 1/20. | The two tasks and their order |
| What information? | Assign **Exogenous** or **Endogenous**, each with probability 1/2. | The information condition across both tasks |
| Who determines access? | Assign **Low** with probability 1/4, **High** with probability 1/2, or **Choice** with probability 1/4. | The assigned treatment across both tasks |

These are independent draws. The proportions are targets in expectation. A particular sample can differ from them.

-   **Low** participants solve each case independently and receive feedback on their own decision.
-   **High** participants see another participant’s recorded attempt on a separate page before each decision. In the pilot, placeholders occupy the space reserved for these records.
-   **Choice** participants decide whether to buy access at different prices. A random price determines whether they receive High or Low for that task. They can therefore receive High in one task and Low in the other.

The condition determines what participants learn about the example. In Exogenous, the study provides information about the other person or their case. In Endogenous, some of that information is withheld and participants may be asked to estimate it. The precise information varies by task.

**Interpretation.** Comparing randomly assigned High and Low measures the effect of being offered examples under the study protocol. People who choose to buy examples may differ from those who decline. A simple comparison of buyers and nonbuyers also captures those differences.

### Sequence within a task

| When | What happens |
|------------------------------------|------------------------------------|
| Before round 1 | Instructions → price list when applicable → treatment reveal → initial predictions |
| Rounds 1–5 | Example if eligible → own decision → feedback |
| Immediately after round 5 feedback | Update the prediction for round 10. Some participants also revise their estimate of the other person’s score. |
| Rounds 6–10 | Example if eligible → own decision → feedback |
| After task 1 | Begin the second task with new instructions. Overall round 11 is round 1 of task 2. |
| After task 2 | Draw one payment item for each task and show the combined payoff. |

### How access is priced

The **multiple price list (MPL)** asks whether the participant would buy examples for the entire task at each of five prices, currently 0, 1, 2, 3 and 4 points. Once someone declines a price, they must also decline all higher prices. Accepting every row or declining every row is allowed.

Everyone answers the first MPL before learning their assigned treatment. Only Choice participants repeat it before task 2. For fixed Low and High, responses are recorded and do not change access or create a cost. In the exogenous condition, the MPL says that any example will come from an average performer.

For Choice, one of the five rows is drawn uniformly for each task. If the participant chose Example in that row, they receive all ten examples and pay the selected price once. Otherwise they pay zero and receive no examples.

**Example.** Someone accepts prices 0, 1 and 2 and declines 3 and 4. They have a 3/5 chance of receiving examples. If row 3 is selected, its price is 2 points. If row 4 is selected, they decline and pay nothing.

## Five tasks {#five-tasks}

| Task | Participant’s decision | Performance measure |
|------------------------|------------------------|------------------------|
| Two urns | Estimate the probability that an observed ball came from the left urn. | Continuous accuracy score between 0 and 2 per round |
| General knowledge | Choose one of four answers. | Correct answer, scored 0 or 1 |
| Inventory ordering | Choose the order quantity with the highest expected profit. | Optimal order, scored 0 or 1.  (to be changed to realized profit) |
| Decoding | Apply a hidden two-step procedure to a new message. | Exact final answer, scored 0 or 1. The intermediate answer is assessed separately. |
| Robot inspection | Accept or reject a robot using a hidden classification rule. | Correct classification, scored 0 or 1 |

For each binary task, summing the ten round scores gives performance out of ten. Only one item is selected for payment. The ten-round total describes overall performance. Learning over time requires a separate comparison of earlier and later performance.

### Two urns

The left urn has a red majority and the right urn a blue majority. Each holds ten balls. The compositions change between rounds. The computer independently selects an urn with equal probability and draws a ball. The participant observes the colour and both compositions.

If the observed colour has probability L in the left urn and R in the right, the Bayesian probability of the left urn is **q = L / (L + R)**. The participant enters a percentage. The program divides it by 100 to obtain b.

The pilot uses **2 × [1 − (b − q)²]**, rounded to two decimal places. Feedback shows the Bayesian probability and the accuracy score. For example, with seven red balls on the left, three on the right and a red draw, q is 70%. A 50% report earns 1.92. A 69% report gives 1.9998 before rounding and therefore displays 2.00. The round score in this version is rounded before it is used for payment and forecast evaluation.

### General knowledge

Each round presents one question with four alternatives. The current pilot bank contains one completed question and nine practice entries. A blank question becomes an instructed practice response and is flagged by `practice_item`.

### Inventory ordering

Participants see a demand distribution, purchase cost, selling price and salvage value. They choose 10, 20, 30 or 40 units before seeing demand. Profit equals sales revenue plus the salvage value of leftovers minus the cost of every unit ordered.

The computer calculates expected profit for each feasible order by weighting its possible profits by demand probabilities. The optimal order scores 1. Feedback shows the actual demand and realized profit. It leaves the optimal order hidden.

In the first pilot case, ordering 30 maximizes expected profit at 140. Ordering 40 yields 130 in expectation. If demand happens to be 40, the larger order earns more realized profit, yet ordering 30 still scores 1. The secondary measure divides the chosen order’s expected profit by the maximum attainable expected profit. It can be negative.

### Decoding

Participants enter an intermediate sequence and a final answer for each four-digit message. They know that they first rearrange the digits and then change one or more digits. They must discover the particular operations. One of three rules is drawn with equal probability and stays fixed across all ten messages.

<details>

<summary>Researcher reference — decoding answer rules</summary>

| Pilot label | First operation | Second operation | Example for 3627 |
|------------------|------------------|------------------|------------------|
| Easy | Reverse the sequence | Add 1 to every digit | 7263 → 8374 |
| Medium | Swap the first and last digits | Add 1 to the middle two digits | 7623 → 7733 |
| Hard | Move the first digit to the end | Add 1 to every even digit | 6273 → 7373 |

Only an exact final answer earns the round point. A participant can earn that point despite an incorrect intermediate entry. Both responses are retained. The intermediate feedback switch controls whether the correct first step is shown. The difficulty labels still require piloting.

</details>

### Robot inspection

Participants inspect ten robots drawn without replacement from 32 designs. The same hidden rule applies throughout. After each response, participants learn the correct classification. Under the current design, High participants first see the other inspector’s choice for the **same robot**.

<details>

<summary>Researcher reference — robot rule and sampling</summary>

A robot passes if it has at least two of the following features — two eyes, a round antenna tip and three buttons. Body colour and hand shape are irrelevant. The five binary features produce 32 appearances and eight distinct combinations of the three relevant features.

The bank contains 16 Accept and 16 Reject cases. The default random draw can give a participant more of one label than the other. Balanced mode selects five of each and shuffles them. Fixed mode presents the same ten IDs in the same order.

</details>

## Beliefs {#beliefs}

### Participants’ predictions about themselves

Each task has **three predictions eligible for payment**. Before round 1, participants predict their performance in rounds 5 and 10 separately. Immediately after round 5 feedback, they update their prediction for round 10.

In Two urns, participants predict **their own future accuracy score in points**, from 0 to 2. This differs from the probability report about the source urn that they make during a decision. In the other four tasks, participants predict their chance of a correct decision from 0% to 100%.

### What participants see and estimate about the other person

The table describes the intended example content once the pre-experiment records are loaded. “Peer” means the participant whose recorded work is shown. High includes Choice participants who obtain access.

| Task | Information common to High | Additional exogenous information | Endogenous High estimate |
|------------------|------------------|------------------|------------------|
| Two urns | Peer’s draw and prediction | Both example urn compositions | Estimate the number of red balls in the peer’s left urn each round, after seeing the draw and prediction. |
| General knowledge | Peer’s answer to the question | Total correct out of ten, without labeling individual answers | Estimate the total once, before seeing the first answer. |
| Inventory | Peer’s order, realized demand and profit in another case | Example demand distribution | No additional estimate in this version. |
| Decoding | Peer’s intermediate and final responses to a different input under the same rule | Statement that the peer performed close to average | Estimate the peer’s total out of ten before round 1 and again after round 5. |
| Robots | Peer’s classification of the same robot | Statement that the peer performed close to average | Estimate the peer’s total out of ten before round 1 and again after round 5. |

Low participants never see peer responses or answer peer questions. Peer estimates are collected for analysis and excluded from payment. Endogenous urn examples appear together with the composition question. The participant then makes their own decision on a separate page.

## Payment {#payment}

The access draw and the earnings draw serve different purposes. The first determines whether Choice participants buy examples. The second determines which item can earn a bonus.

After both tasks finish, the computer draws **one of 13 items independently for each task**. Each item has probability 1/13.

| Selected item | Probability | Payment rule |
|------------------------|------------------------|------------------------|
| One of ten decisions | 10/13 in total | Pay the selected urn accuracy score directly, or 2 points for a correct decision and zero for an incorrect one in any other task. |
| One of three own predictions | 3/13 in total | Use prediction accuracy to determine the chance of winning a fixed 2-point prize. A loss pays zero. |

No task pays both bonuses. Two forecast selections across the two tasks occur with probability (3/13)², approximately **5.33%**. Selection alone does not guarantee a win.

### Forecast lottery

The chance of winning is **1 − e²**, where e is the normalized forecast error.

-   **Urns** — subtract actual accuracy points from predicted points and divide the difference by 2.
-   **Other tasks** — divide the forecast percentage by 100 and subtract the outcome, coded 1 for correct and 0 for incorrect.

For a 70% prediction followed by a correct answer, the chance of winning is 1 − (0.70 − 1)² = 91%. After an incorrect answer, it is 1 − (0.70 − 0)² = 51%. In either case, the lottery pays 2 or 0 points.

### Worked payment example

**Task payoff = 4-point endowment + selected bonus − example cost.**

| Task | Selected item | Endowment | Bonus | Cost | Payoff |
|------------|------------|-----------:|-----------:|-----------:|-----------:|
| Robots | Correct decision, examples purchased for 2 | 4 | 2 | 2 | 4 |
| Inventory | Forecast selected, lottery lost, examples declined | 4 | 0 | 0 | 4 |
| **Total** |  | **8** | **2** | **2** | **8** |

The cost is deducted once even when a forecast is selected or the bonus is zero. Only Choice participants who buy access pay a cost. The demo uses hypothetical points. The final cash conversion and participation fee require confirmation.

## Decisions for review {#decisions-for-review}

| Question | Current pilot choice and its implication |
|------------------------------------|------------------------------------|
| What counts as learning? | Correct totals measure performance. Decide whether improvement should compare rounds 5 and 10, average early and late rounds, or use the full learning curve. A single difficult question can change a round-to-round comparison. |
| Which urn benchmark should determine accuracy? | The pilot uses the Bayesian posterior. The document that explains the procedures uses the realized source and mentions a 0–10 scale. Confirm the benchmark, number of reports, rounding and conversion into payment points separately. |
| What is the intended price range? | The largest bonus is 2 points. If examples affect only that task’s monetary payoff, paying 3 or 4 points costs more than the largest possible gain. Consider a finer price grid or different stakes. |
| Should robot examples allow copying? | Same-case advice allows direct reliance on the peer and lets participants assess that advice after feedback. A different demonstration case places more weight on transfer. Decide this before collecting peer responses. |
| How should peers be selected? | Define the reference group and tolerance for “close to average.” A peer who is average over 32 robots may score differently on a particular ten. Match responses by case ID. For decoding, match the rule and use different inputs. Preserve peer mistakes. |
| What makes inventory cases comparable? | Confirm whether examples should share the profit formula, the relative costs of over- and under-ordering, or the optimal order’s rank. Decide whether participants also see the example’s unit prices. |
| How much guidance should decoding provide? | The current instructions reveal the operation order and feedback shows the intermediate step. Pilot whether Low participants can discover the rule without reaching near-perfect scores immediately. |
| Should the information conditions differ in the questions they ask? | Some endogenous participants give extra estimates. Decide whether the additional attention this creates is part of the intended treatment. Confirm the average-performer wording in the first MPL, including for participants later assigned Low. |

## Code and data {#code-and-data}

<details>

<summary><strong>Where to make changes</strong></summary>

| File or location | Responsibility |
|------------------------------------|------------------------------------|
| [settings.py](settings.py) | Session configurations, demo size, app sequence, currency and participation fee |
| [catalog.py](catalog.py) | The five active task keys and display names |
| [assignment/**init**.py](assignment/__init__.py) and [Welcome.html](assignment/Welcome.html) | Task order, condition and treatment assignment, optional meeting overrides and introduction |
| [tasks/**init**.py](tasks/__init__.py) | Player fields, round setup, page order, example eligibility, forecast questions and payment selection |
| [payment_rules.py](payment_rules.py) | Endowment, prize sizes, urn accuracy and forecast win probability |
| [MPL.html](tasks/MPL.html), [TreatmentReveal.html](tasks/TreatmentReveal.html) and [Beliefs.html](tasks/Beliefs.html) | Price choices, access announcement and prediction forms |
| [Example.html](tasks/Example.html) and [ExampleEstimate.html](tasks/ExampleEstimate.html) | Shared examples and the special urn and knowledge estimates |
| [Instructions.html](tasks/Instructions.html), [Feedback.html](tasks/Feedback.html) and [Summary.html](tasks/Summary.html) | Task descriptions, round results and payment breakdown |
| [urns.py](tasks/urns.py) and [UrnDiagram.html](tasks/UrnDiagram.html) | Urn compositions, draws, posterior calculation and illustrations |
| [knowledge.py](tasks/knowledge.py) and [knowledge.csv](tasks/data/knowledge.csv) | Questions and answer options. Use IDs GK01–GK10 and keys A–D. |
| [inventory.py](tasks/inventory.py) | Demand scenarios, feasible orders and profit calculations |
| [decoding.py](tasks/decoding.py) | Rule definitions, `ACTIVE_RULES`, `INPUTS` and `SHOW_INTERMEDIATE` |
| [robots.py](tasks/robots.py) and [RobotDiagram.html](tasks/RobotDiagram.html) | Case bank, `MODE`, classification rule, example matching and illustrations |
| [assignment/tests.py](assignment/tests.py) and [tasks/tests.py](tasks/tests.py) | Automated participants that exercise the assignment and task pages |

The app sequence is always `assignment` followed by `tasks`. The second app runs 20 rounds. In each round, the assigned task determines which decision page is displayed. This lets the same app present the five tasks in different orders.

</details>

<details>

<summary><strong>Reading an export</strong></summary>

In `tasks.csv`, identify the participant and use `player.position` and `player.task_round` to distinguish the two ten-round tasks. The table below omits the `player.` prefix. Empty task-specific fields are expected when another task is active.

| What to inspect | Fields and timing |
|------------------------------------|------------------------------------|
| Task identity | `task`, `position`, `task_round`. Overall rounds 1 and 11 are the two task starts. |
| Assigned versus realized access | Participant condition and treatment, then `learning_level` from the first round of each task. A stored peer response alone does not establish exposure. |
| Price list | `row_1` through `row_5`, `selected_row`, `selected_price`, `demo_cost`. Only Choice has a binding draw. |
| Own beliefs | `initial_r5` and `initial_r10` on task round 1, `updated_r10` on task round 5 |
| Round performance | `score` for every task and `correct` for the four binary tasks. Keep urn scores in their own units unless an explicit normalization is chosen. |
| Case and difficulty | `left_red`, `right_red`, `ball`, `posterior`, `item_id`, `practice_item`, `case_id`, `decode_rule`, `robot_id`, `robot_order` |
| Secondary measures | `relative_profit` and `decode_step_ok` per round. Task-end fields include `inventory_total`, `inventory_mean_relative`, `decode_total`, `decode_step_total` and `robot_total`. |
| Payments | Overall rounds 10 and 20 after completion. Exactly one of `paid_round` and `paid_belief` should be populated per task. Check `decision_bonus`, `belief_bonus`, `payment_endowment`, `payment_cost` and `payoff`. |

</details>

### Checks before data collection

Run the automated participants in a development copy with the environment activated.

``` bash
otree test click_demo 20 --export
```

For the optional meeting configuration, use `otree test meeting_demo 15 --export`. The first ten meeting participants have fixed assignments and must be excluded from any check of random allocation.

-   Verify both task positions, both information conditions, Low, High and both Choice outcomes. A small randomized session may miss combinations.
-   Replace every pending example and practice question. Check that the same peer is used consistently where the participant predicts one person’s total.
-   Confirm that the peer’s identity, hidden information and the scoring key are absent from the participant view. Keep real response data and credentials out of public repositories. Collapsed researcher notes in this README are publicly readable.
-   Check the payment arithmetic against exported records. Confirm that the approved payment terms match the welcome screen, task instructions and recruitment materials.
-   Pilot with people before interpreting difficulty or learning. Automated participants can test page flow and scoring but cannot establish whether participants understand the task.
