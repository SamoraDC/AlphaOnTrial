module

public import Common
public import IndustryMomentum

/-!
# Moskowitz and Grinblatt (1999) after the sample: why slowness decides, and where the fall was

A rule that ranks industries every month and holds each ranking for `h` months replaces only one part in `h` of its positions.
So its trading is bounded by `4 / h` dollars a month plus what prices moved, whatever the rankings say. That separates the rule of one month,
whose trades cost more than it gains, from the rule of six months, whose gain is as small but whose trades are few.
The second part uses the split of the paper: if momentum falls while its industry part does not, the fall is inside industries.
-/

@[expose] public section

open Finset

namespace IndustryMomentumOutcome

section Trading

variable {Industry : Type*} [Fintype Industry]

/-- Dollars in a list of positions, bought and sold ones alike. -/
def dollars (x : Industry → ℝ) : ℝ := ∑ i, |x i|

/-- Average over the first `n` months. -/
noncomputable def average (n : ℕ) (f : ℕ → ℝ) : ℝ := (∑ t ∈ range n, f t) / n

/-- What is held in month `t`: equal parts of the last `h` rankings, those numbered `t` to `t + h - 1`. -/
noncomputable def held (h : ℕ) (ranking : ℕ → Industry → ℝ) (t : ℕ) (i : Industry) : ℝ := (∑ s ∈ range h, ranking (t + s) i) / h

/-- Dollars that prices alone moved in month `t`: the positions they left, `carried`, against those that were held. -/
noncomputable def moved (h : ℕ) (ranking carried : ℕ → Industry → ℝ) (t : ℕ) : ℝ := dollars fun i => held h ranking t i - carried t i

/-- Dollars bought and sold at the end of month `t`, from what prices left to what is held next. -/
noncomputable def traded (h : ℕ) (ranking carried : ℕ → Industry → ℝ) (t : ℕ) : ℝ :=
  dollars fun i => held h ranking (t + 1) i - carried t i

/-- What is left of the gain of a month after `cost` for every dollar traded. -/
noncomputable def net (gain : ℕ → ℝ) (cost : ℝ) (h : ℕ) (ranking carried : ℕ → Industry → ℝ) (t : ℕ) : ℝ :=
  gain t - cost * traded h ranking carried t

omit [Fintype Industry] in
/-- From one month to the next one ranking leaves and one comes; all others stay. -/
theorem held_changes (h : ℕ) (ranking : ℕ → Industry → ℝ) (t : ℕ) (i : Industry) :
    held h ranking (t + 1) i - held h ranking t i = (ranking (t + h) i - ranking t i) / h := by
  have ahead : ∑ s ∈ range h, ranking (t + 1 + s) i = ∑ s ∈ range h, ranking (t + (s + 1)) i :=
    sum_congr rfl fun s _ => by rw [add_assoc, add_comm 1 s]
  have one := sum_range_succ (fun s => ranking (t + s) i) h
  have two := sum_range_succ' (fun s => ranking (t + s) i) h
  rw [held, held, ahead, ← sub_div]
  congr 1
  simp only [add_zero] at two
  linarith

/-- **Slow rules trade little.** Every ranking has at most one dollar on each side. Then a rule that holds each ranking for `h` months
trades at most `4 / h` dollars a month plus what prices moved, for any number of industries and any rankings. -/
theorem slow_rules_trade_little {h : ℕ} (holds : 0 < h) (ranking carried : ℕ → Industry → ℝ) (sides : ∀ t, dollars (ranking t) ≤ 2) (t : ℕ) :
    traded h ranking carried t ≤ 4 / h + moved h ranking carried t := by
  have positive : (0 : ℝ) < h := Nat.cast_pos.2 holds
  have each (i : Industry) : |held h ranking (t + 1) i - carried t i|
      ≤ (|ranking (t + h) i| + |ranking t i|) / h + |held h ranking t i - carried t i| := by
    have cut : held h ranking (t + 1) i - carried t i
        = (ranking (t + h) i - ranking t i) / h + (held h ranking t i - carried t i) := by rw [← held_changes]; ring
    rw [cut]
    refine (abs_add_le _ _).trans (add_le_add_left ?_ _)
    rw [abs_div, abs_of_pos positive]
    exact div_le_div_of_nonneg_right (abs_sub _ _) positive.le
  calc traded h ranking carried t
      ≤ ∑ i, ((|ranking (t + h) i| + |ranking t i|) / h + |held h ranking t i - carried t i|) := sum_le_sum fun i _ => each i
    _ = (dollars (ranking (t + h)) + dollars (ranking t)) / h + moved h ranking carried t := by
        simp only [sum_add_distrib, ← sum_div, dollars, moved]
    _ ≤ 4 / h + moved h ranking carried t :=
        add_le_add_left (div_le_div_of_nonneg_right (by linarith [sides (t + h), sides t]) positive.le) _

/-- The bound is reached: two industries that change places every month cost a rule of one month four dollars of trades. -/
example : traded 1 (fun t (i : Bool) => if i then (-1 : ℝ) ^ t else -(-1) ^ t) (fun t i => if i then (-1 : ℝ) ^ t else -(-1) ^ t) 0 = 4
    ∧ dollars (fun i : Bool => if i then (1 : ℝ) else -1) = 2 := by
  constructor <;> norm_num [traded, held, dollars]

/-- **When a rule pays.** It earns something after costs exactly when the average cost of its trades is below its average gain. Holding long
enough is sufficient: a gain above `cost * (4 / h + drift)`, where `drift` is what prices moved on average. -/
theorem pays_after_costs {n h : ℕ} (months : 0 < n) (holds : 0 < h) (gain : ℕ → ℝ) {cost : ℝ} (costly : 0 ≤ cost)
    (ranking carried : ℕ → Industry → ℝ) (sides : ∀ t, dollars (ranking t) ≤ 2) :
    (0 < average n (net gain cost h ranking carried) ↔ cost * average n (traded h ranking carried) < average n gain) ∧
      (cost * (4 / h + average n (moved h ranking carried)) < average n gain → 0 < average n (net gain cost h ranking carried)) := by
  have positive : (0 : ℝ) < n := Nat.cast_pos.2 months
  have cut : average n (net gain cost h ranking carried) = average n gain - cost * average n (traded h ranking carried) := by
    simp only [average, net, sum_sub_distrib, ← mul_sum, sub_div, mul_div_assoc]
  have little : average n (traded h ranking carried) ≤ 4 / h + average n (moved h ranking carried) := by
    have := sum_le_sum fun t (_ : t ∈ range n) => slow_rules_trade_little holds ranking carried sides t
    rw [sum_add_distrib, sum_const, card_range, nsmul_eq_mul] at this
    rw [average, average, div_le_iff₀ positive, add_mul, div_mul_cancel₀ _ positive.ne']
    linarith
  rw [cut, sub_pos]
  exact ⟨Iff.rfl, fun enough => (mul_le_mul_of_nonneg_left little costly).trans_lt enough⟩

/-- The conditions can hold together: a ranking that never changes, held for four months, pays with a gain of 1 and a cost of 0.1. -/
example : ∃ ranking : ℕ → Bool → ℝ, (∀ t, dollars (ranking t) ≤ 2) ∧ 0 < average 1 (net (fun _ => 1) 0.1 4 ranking ranking) := by
  refine ⟨fun _ i => if i then 1 else -1, fun t => by norm_num [dollars], ?_⟩
  refine (pays_after_costs one_pos (by norm_num) _ (by norm_num) _ _ fun t => by norm_num [dollars]).2 ?_
  norm_num [average, moved, held, dollars]

end Trading

section Split

/-- Average over a set of months. -/
noncomputable def over {Month : Type*} (S : Finset Month) (f : Month → ℝ) : ℝ := (∑ m ∈ S, f m) / #S

/-- Two parts that add up to the whole in every month: if the first did not fall between two periods, the second fell by at least as much as the
whole. This holds for the split of the paper and for a regression, where the first part is a fixed holding of the industry strategy. -/
theorem the_rest_fell {A B : Type*} (S : Finset A) (T : Finset B) {whole part rest : A → ℝ} {whole' part' rest' : B → ℝ}
    (adds : ∀ m, whole m = part m + rest m) (adds' : ∀ m, whole' m = part' m + rest' m) (stayed : over S part ≤ over T part') :
    over S whole - over T whole' ≤ over S rest - over T rest' := by
  have one : over S whole = over S part + over S rest := by simp only [over, adds, sum_add_distrib, add_div]
  have two : over T whole' = over T part' + over T rest' := by simp only [over, adds', sum_add_distrib, add_div]
  linarith

variable {A B Stock Stock' Industry : Type*} [Fintype Stock] [Fintype Stock'] [DecidableEq Industry]

/-- **Where the fall was.** `x` are the past and `y` the next returns of all stocks in each month of the sample `S`, and `x'`, `y'` those of the
later months `T`, when other stocks may be traded. If the profit of industry momentum did not fall, then all that momentum lost, or more, was
lost by the strategy that compares stocks only inside their industries. -/
theorem fall_inside_industries (S : Finset A) (T : Finset B) (industry : Stock → Industry) (industry' : Stock' → Industry)
    (x y : A → Stock → ℝ) (x' y' : B → Stock' → ℝ)
    (stayed : over S (fun m => IndustryMomentum.between industry (x m) (y m)) ≤ over T fun m => IndustryMomentum.between industry' (x' m) (y' m)) :
    over S (fun m => IndustryMomentum.profit (x m) (y m)) - over T (fun m => IndustryMomentum.profit (x' m) (y' m))
      ≤ over S (fun m => IndustryMomentum.within industry (x m) (y m)) - over T fun m => IndustryMomentum.within industry' (x' m) (y' m) :=
  the_rest_fell S T (fun m => IndustryMomentum.split industry (x m) (y m)) (fun m => IndustryMomentum.split industry' (x' m) (y' m)) stayed

/-- The condition can hold while momentum does fall: in two industries of two stocks each, the better stock of each goes on rising in the first
period and no longer does so in the second. -/
example : ∃ x y y' : Unit → Bool × Bool → ℝ,
    over {()} (fun m => IndustryMomentum.between Prod.fst (x m) (y m)) ≤ over {()} (fun m => IndustryMomentum.between Prod.fst (x m) (y' m))
      ∧ over {()} (fun m => IndustryMomentum.profit (x m) (y' m)) < over {()} (fun m => IndustryMomentum.profit (x m) (y m)) := by
  refine ⟨fun _ i => if i.2 then 1 else -1, fun _ i => if i.2 then 1 else -1, fun _ _ => 0, ?_, ?_⟩
  · refine le_of_eq ?_
    have flat (i : Bool × Bool) : #{j : Bool × Bool | j.1 = i.1 ∧ j.2 = true} = 1 := by revert i; decide
    have low (i : Bool × Bool) : #{j : Bool × Bool | j.1 = i.1 ∧ j.2 = false} = 1 := by revert i; decide
    have better : #{j : Bool × Bool | j.2 = true} = 2 := by decide
    have worse : #{j : Bool × Bool | j.2 = false} = 2 := by decide
    simp [over, IndustryMomentum.between, IndustryMomentum.average, IndustryMomentum.industryAverage, IndustryMomentum.peers, sum_ite,
      filter_filter, flat, low, better, worse]
  · simp [over, IndustryMomentum.profit, IndustryMomentum.average, Fintype.sum_prod_type]

/-- The same for the regression that was measured: `b` and `b'` are the slopes of stock momentum on industry momentum in the two periods. -/
theorem fall_beyond_industries (S : Finset A) (T : Finset B) (stocks industries : A → ℝ) (stocks' industries' : B → ℝ) (b b' : ℝ)
    (stayed : over S (fun m => b * industries m) ≤ over T fun m => b' * industries' m) :
    over S stocks - over T stocks' ≤ over S (fun m => stocks m - b * industries m) - over T fun m => stocks' m - b' * industries' m :=
  the_rest_fell S T (fun _ => by ring) (fun _ => by ring) stayed

end Split

/-! ### The numbers, in percent per month and dollars per dollar on each side -/

-- measured: one_month.after_sample.estimate
/-- Gain of the rule of one month after the sample. -/
noncomputable def fastGain : ℝ := 0.366009
-- measured: one_month.after_sample.details.turnover
/-- What it trades in a month. -/
noncomputable def fastTraded : ℝ := 3.21297
-- measured: one_month.after_sample.details.cost
noncomputable def fastCost : ℝ := 1.09241
-- measured: industry_momentum.after_sample.estimate
/-- Gain of the rule of six months after the sample. -/
noncomputable def slowGain : ℝ := 0.365203
-- measured: industry_momentum.after_sample.details.turnover
noncomputable def slowTraded : ℝ := 0.55944
-- measured: industry_momentum.after_sample.net.t
/-- The t-value of what is left of it after costs. -/
noncomputable def slowNetT : ℝ := 1.10177
-- measured: industry_momentum.after_sample.n
noncomputable def months : ℝ := 375
-- measured: split[Portfolios = our strategy, held six months; Months = In the sample][Stock momentum %]
noncomputable def stocksSample : ℝ := 0.799353
-- measured: split[Portfolios = our strategy, held six months; Months = After the sample][Stock momentum %]
noncomputable def stocksLater : ℝ := 0.504543
-- measured: split[Portfolios = our strategy, held six months; Months = In the sample][Explained %]
noncomputable def explainedSample : ℝ := 0.290506
-- measured: split[Portfolios = our strategy, held six months; Months = After the sample][Explained %]
noncomputable def explainedLater : ℝ := 0.392936
-- measured: split[Portfolios = our strategy, held six months; Months = In the sample][Left %]
noncomputable def leftSample : ℝ := 0.508847
-- measured: split[Portfolios = our strategy, held six months; Months = After the sample][Left %]
noncomputable def leftLater : ℝ := 0.111608

/-- What one dollar of trades costs, as the design assumes. -/
noncomputable def costPerDollar : ℝ := fastCost / fastTraded

/-- **Two rules with the same gain.** The trades of the rule of one month cost almost three times its gain. Those of the rule of six months cost
less than its gain, and would even at `4 / 6` dollars a month, the most that six months of holding need before prices move. -/
theorem same_gain_other_costs : 2.9 * fastGain < costPerDollar * fastTraded ∧ costPerDollar * slowTraded < slowGain
    ∧ slowTraded < 4 / 6 ∧ costPerDollar * (4 / 6) < slowGain := by
  norm_num [costPerDollar, fastGain, fastCost, fastTraded, slowGain, slowTraded]

/-- The little that is left cannot be told from luck. If later months go on as these did, it takes more than 1230 of them, over a hundred years,
before it is expected to reach a t-value of two. -/
theorem a_century_to_know {mean σ m : ℝ} (effect : 0 < mean) (noise : 0 < σ) (more : 0 ≤ m)
    (seen : Common.expectedT mean σ months = slowNetT) (enough : 2 ≤ Common.expectedT mean σ m) : 1230 < m := by
  have := (Common.observations_needed (n := months) effect noise (by norm_num [months]) more (by norm_num : (0 : ℝ) < 2)).1 enough
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, slowNetT]

/-- In the measured split the industry part did not fall, and the rest fell by more than the whole. -/
theorem the_measured_fall : explainedSample ≤ explainedLater ∧ stocksSample - stocksLater < leftSample - leftLater := by
  norm_num [stocksSample, stocksLater, explainedSample, explainedLater, leftSample, leftLater]

end IndustryMomentumOutcome
