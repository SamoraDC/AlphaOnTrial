module

public import Common
public import MechanicalArbitrage

/-!
# Budish, Cramton and Shim (2015) on Bitcoin, 2023 to 2026: the prize is the same for all, the cost is not

A gap between two contracts on the same asset is open to everybody. What it leaves after the cost of the order book, `left`, depends on the gap and on
how late a trader comes. What this trader pays depends on their fee, and they pay it four times: for both contracts, when they open the position and
when they close it. They may choose gaps by what they see when the gaps open. All numbers are in basis points of one leg.

The first two theorems hold for gaps of any distribution: who can earn from speed and choice at all, and how much. The others insert our numbers.
-/

@[expose] public section

open MeasureTheory Set

namespace MechanicalArbitrageOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- A way to choose gaps: `take ω` is the part of an order, from nothing to all of it, that goes into a gap that looks like `ω` when it opens. -/
def Rule (P : Measure Ω) (take : Ω → ℝ) : Prop := AEStronglyMeasurable take P ∧ ∀ ω, 0 ≤ take ω ∧ take ω ≤ 1

/-- Profit per gap seen of a trader who follows `take`, when a round trip leaves `left` after the book and costs `cost` in fees. -/
noncomputable def profit (P : Measure Ω) (left : Ω → ℝ) (cost : ℝ) (take : Ω → ℝ) : ℝ := ∫ ω, take ω * (left ω - cost) ∂P

/-- What the gaps are worth to somebody with this cost: only the part above the cost counts. -/
noncomputable def worth (P : Measure Ω) (left : Ω → ℝ) (cost : ℝ) : ℝ := ∫ ω, max (left ω - cost) 0 ∂P

/-- This is the paper's own prize for one jump, with the cost of the trader in the place of half of the spread. -/
example (law : Measure ℝ) (cost : ℝ) : worth law (fun j => j) cost = MechanicalArbitrage.prize law 1 cost := by
  rw [MechanicalArbitrage.prize, MechanicalArbitrage.rent_eq, one_mul, worth]

/-- The rule that takes exactly the gaps that leave more than they cost. -/
noncomputable def onlyAbove (left : Ω → ℝ) (cost : ℝ) : Ω → ℝ := {ω | cost < left ω}.indicator fun _ => 1

omit [MeasurableSpace Ω] in
theorem onlyAbove_mul (left : Ω → ℝ) (cost : ℝ) (ω : Ω) : onlyAbove left cost ω * (left ω - cost) = max (left ω - cost) 0 := by
  by_cases h : cost < left ω
  · simp [onlyAbove, h, h.le]
  · simp [onlyAbove, h, not_lt.1 h]

section Any

variable [IsProbabilityMeasure P]

omit [IsProbabilityMeasure P] in
theorem above_measurable {left : Ω → ℝ} (known : Integrable left P) (cost : ℝ) : NullMeasurableSet {ω | cost < left ω} P :=
  nullMeasurableSet_lt aemeasurable_const known.aemeasurable

omit [IsProbabilityMeasure P] in
theorem onlyAbove_rule {left : Ω → ℝ} (known : Integrable left P) (cost : ℝ) : Rule P (onlyAbove left cost) := by
  refine ⟨aestronglyMeasurable_const.indicator₀ (above_measurable known cost), fun ω => ?_⟩
  by_cases h : cost < left ω <;> simp [onlyAbove, h]

theorem worth_integrable {left : Ω → ℝ} (known : Integrable left P) (cost : ℝ) : Integrable (fun ω => max (left ω - cost) 0) P :=
  (known.sub (integrable_const cost)).pos_part

theorem worth_pos_iff {left : Ω → ℝ} (known : Integrable left P) (cost : ℝ) : 0 < worth P left cost ↔ 0 < P {ω | cost < left ω} := by
  have positive : 0 ≤ fun ω => max (left ω - cost) 0 := fun ω => le_max_right _ _
  rw [worth, integral_pos_iff_support_of_nonneg positive (worth_integrable known cost)]
  have same : Function.support (fun ω => max (left ω - cost) 0) = {ω | cost < left ω} := by
    ext ω
    simp only [Function.mem_support, mem_ofPred_eq]
    constructor
    · intro h
      by_contra small
      exact h (max_eq_right (by linarith))
    · intro h
      exact (lt_max_of_lt_left (by linarith)).ne'
  rw [same]

/-- **Speed and choice help only below a certain fee.** `left delay ω` is what gaps that look like `ω` when they open leave on average to a trader who
comes `delay` seconds late. If waiting makes no kind of gap better, a delay and a way to choose that earn money exist exactly when some gaps leave
more than four fees without any delay. So a fee works like a wall: gaps below it earn nothing at any speed and by any choice. Nothing is assumed about
how the gaps are distributed. The assumption about waiting can fail in a market: a distance may first grow. A trader who chooses by what they see
after the opening is not covered. -/
theorem speed_helps_only_below_a_fee {left : ℝ → Ω → ℝ} (known : Integrable (left 0) P)
    (later_is_never_better : ∀ delay, 0 ≤ delay → ∀ᵐ ω ∂P, left delay ω ≤ left 0 ω) {fee : ℝ} :
    (∃ delay, 0 ≤ delay ∧ ∃ take, Rule P take ∧ 0 < profit P (left delay) (4 * fee) take) ↔ 0 < P {ω | 4 * fee < left 0 ω} := by
  constructor
  · rintro ⟨delay, late, take, rule, pays⟩
    by_contra none
    have small : ∀ᵐ ω ∂P, ¬ 4 * fee < left 0 ω := by
      rw [ae_iff]
      simpa using none
    refine absurd pays (not_lt.2 (integral_nonpos_of_ae ?_))
    filter_upwards [small, later_is_never_better delay late] with ω low worse
    exact mul_nonpos_of_nonneg_of_nonpos (rule.2 ω).1 (by linarith [not_lt.1 low])
  · intro some
    refine ⟨0, le_rfl, onlyAbove (left 0) (4 * fee), onlyAbove_rule known _, ?_⟩
    simp only [profit, onlyAbove_mul]
    exact (worth_pos_iff known _).2 some

/-- **What choice can earn, and what a lower fee adds.** No way to choose earns more than `worth`, and taking exactly the gaps above the cost earns
it. If the cost falls from `cost` to `cheaper`, the best choice gains at least the difference on every gap that paid before, and at most the
difference on every gap that pays at the lower cost. So a lower fee is worth little as long as few gaps exceed it. -/
theorem best_choice_and_a_lower_fee {left : Ω → ℝ} (known : Integrable left P) {cheaper cost : ℝ} (order : cheaper ≤ cost) :
    (∀ take, Rule P take → profit P left cost take ≤ worth P left cost)
      ∧ Rule P (onlyAbove left cost) ∧ profit P left cost (onlyAbove left cost) = worth P left cost
      ∧ (cost - cheaper) * P.real {ω | cost < left ω} ≤ worth P left cheaper - worth P left cost
      ∧ worth P left cheaper - worth P left cost ≤ (cost - cheaper) * P.real {ω | cheaper < left ω} := by
  have share (c : ℝ) : (cost - cheaper) * P.real {ω | c < left ω} = ∫ ω, {ω | c < left ω}.indicator (fun _ => cost - cheaper) ω ∂P := by
    rw [integral_indicator₀ (above_measurable known c), setIntegral_const, smul_eq_mul, mul_comm]
  have part (c : ℝ) : Integrable ({ω | c < left ω}.indicator fun _ => cost - cheaper) P :=
    (integrable_const _).indicator₀ (above_measurable known c)
  have more : Integrable (fun ω => max (left ω - cheaper) 0 - max (left ω - cost) 0) P :=
    (worth_integrable known cheaper).sub (worth_integrable known cost)
  have change : worth P left cheaper - worth P left cost = ∫ ω, (max (left ω - cheaper) 0 - max (left ω - cost) 0) ∂P :=
    (integral_sub (worth_integrable known cheaper) (worth_integrable known cost)).symm
  refine ⟨fun take rule => ?_, onlyAbove_rule known cost, by simp only [profit, onlyAbove_mul, worth], ?_, ?_⟩
  · have fits : Integrable (fun ω => take ω * (left ω - cost)) P :=
      (known.sub (integrable_const cost)).bdd_mul (c := 1) rule.1
        (Filter.Eventually.of_forall fun ω => by rw [Real.norm_eq_abs, abs_of_nonneg (rule.2 ω).1]; exact (rule.2 ω).2)
    refine integral_mono fits (worth_integrable known cost) fun ω => ?_
    obtain ⟨low, high⟩ := rule.2 ω
    dsimp only
    rcases le_total (left ω - cost) 0 with h | h
    · exact (mul_nonpos_of_nonneg_of_nonpos low h).trans (le_max_right _ _)
    · exact (mul_le_of_le_one_left h high).trans (le_max_left _ _)
  · rw [share, change]
    refine integral_mono (part cost) more fun ω => ?_
    by_cases h : cost < left ω
    · have h' : cheaper ≤ left ω := order.trans h.le
      simp [h, h.le, h']
    · simp only [indicator, mem_ofPred_eq, h, ite_false]
      exact sub_nonneg.2 (max_le_max (by linarith) le_rfl)
  · rw [share, change]
    refine integral_mono more (part cheaper) fun ω => ?_
    by_cases h : cheaper < left ω
    · have : left ω - cost ≤ max (left ω - cost) 0 := le_max_left _ _
      simp only [indicator, mem_ofPred_eq, h, ite_true, max_eq_left (sub_nonneg.2 h.le)]
      linarith
    · have h' : left ω ≤ cost := (not_lt.1 h).trans order
      simp [h, not_lt.1 h, h']

end Any

-- measured: both_legs[Delay, s = 0][At mid-prices]
/-- An average round trip without delay, at mid-prices. -/
noncomputable def atMid : ℝ := 1.13543
-- measured: both_legs[Delay, s = 0][Half-spreads]
/-- The least that the four orders at the market lose to the order book, whatever their size. -/
noncomputable def halfSpreads : ℝ := 0.109571
-- measured: both_legs[Delay, s = 0][Before fees]
/-- What an order of 10,000 dollars in each leg keeps after the book and before fees. -/
noncomputable def beforeFees : ℝ := 0.197185
-- measured: both_legs[Delay, s = 0][After the best fees]
noncomputable def afterBestFees : ℝ := -8.09897
/-- The best public fee for one order: a quarter of what the four fees took, averaged over the 78 days on which the book had enough waiting orders for
every order of ours. Over all 86 days it is a little lower, 2.04 instead of 2.07; the theorems below leave more room than that. -/
noncomputable def bestFee : ℝ := (beforeFees - afterBestFees) / 4
-- measured: paper[Number = … mean, bp][Later days]
/-- What the average gap promises when it opens. -/
noncomputable def meanPromise : ℝ := 0.771773
-- measured: paper[Number = … 99th percentile, bp][Later days]
/-- One gap in a hundred promises more than this: the percentile of each day, averaged over the days. -/
noncomputable def topPromise : ℝ := 1.9785
/-- What the smallest orders kept on average beyond the promise, because the distance moves beyond its usual value when it comes back. -/
noncomputable def overshoot : ℝ := atMid - halfSpreads - meanPromise

/-- **What went wrong: the wall stands above nearly all gaps.** Take a day like our average day, on which at most one gap in a hundred promises more
than the measured percentile. For whoever pays the best public fee or a higher one, a gap that leaves more than four fees is then one of two things:
it promised more than that percentile, or it kept over twenty times the average overshoot (5 basis points) beyond its promise. So at most one gap in a
hundred pays, plus the share of those lucky ones. Nothing is assumed about how large that share is, and we did not measure it; the average overshoot
only says how far away it is. -/
theorem a_public_fee_needs_a_rare_gap [IsProbabilityMeasure P] {promise left : Ω → ℝ} (rare : P.real {ω | topPromise < promise ω} ≤ 1 / 100)
    {fee : ℝ} (public_fee : bestFee ≤ fee) :
    (∀ ω, 4 * fee < left ω → topPromise < promise ω ∨ promise ω + 20 * overshoot < left ω)
      ∧ P.real {ω | 4 * fee < left ω} ≤ 1 / 100 + P.real {ω | promise ω + 20 * overshoot < left ω} := by
  have wall : topPromise + 20 * overshoot < 4 * bestFee := by
    norm_num [topPromise, overshoot, atMid, halfSpreads, meanPromise, bestFee, beforeFees, afterBestFees]
  have one_of_two : ∀ ω, 4 * fee < left ω → topPromise < promise ω ∨ promise ω + 20 * overshoot < left ω := fun ω pays => by
    by_contra! neither
    linarith [neither.1, neither.2]
  refine ⟨one_of_two, ?_⟩
  calc P.real {ω | 4 * fee < left ω} ≤ P.real ({ω | topPromise < promise ω} ∪ {ω | promise ω + 20 * overshoot < left ω}) :=
        measureReal_mono one_of_two
    _ ≤ P.real {ω | topPromise < promise ω} + P.real {ω | promise ω + 20 * overshoot < left ω} := measureReal_union_le _ _
    _ ≤ 1 / 100 + P.real {ω | promise ω + 20 * overshoot < left ω} := by linarith

/-- **Without choice, every trader who pays a public fee loses.** Whoever takes every gap with four orders at the market and earns something, at any
speed, pays less than a seventh of the best public fee. `average delay` is what a gap leaves on average; without delay it is at most what the smallest
order kept, which pays only the half-spreads. That waiting makes the average worse is what we saw at five delays up to one second
(`results/both_legs.csv`). -/
theorem who_earns_pays_less_than_a_seventh {average : ℝ → ℝ} (later_is_never_better : ∀ delay, 0 ≤ delay → average delay ≤ average 0)
    (start : average 0 ≤ atMid - halfSpreads) {fee delay : ℝ} (late : 0 ≤ delay) (earns : 0 < average delay - 4 * fee) : 7 * fee < bestFee := by
  have worse := later_is_never_better delay late
  have start_is_small : 7 * (atMid - halfSpreads) < 4 * bestFee := by norm_num [atMid, halfSpreads, bestFee, beforeFees, afterBestFees]
  linarith

/-- The assumptions of the first theorem can hold, and both sides of the wall can occur: gaps that all start at ten basis points and lose one per
second earn something at a fee of two and nothing at a fee of three. -/
example : let left : ℝ → ℝ → ℝ := fun delay gap => gap - delay
    Integrable (left 0) (Measure.dirac 10) ∧ (∀ delay, 0 ≤ delay → ∀ᵐ gap ∂(Measure.dirac (10 : ℝ)), left delay gap ≤ left 0 gap)
      ∧ 0 < Measure.dirac (10 : ℝ) {gap | 4 * 2 < left 0 gap} ∧ ¬ 0 < Measure.dirac (10 : ℝ) {gap | 4 * 3 < left 0 gap} := by
  refine ⟨integrable_dirac (by simp), fun delay late => Filter.Eventually.of_forall fun gap => ?_, ?_, ?_⟩
  · dsimp only
    linarith
  · norm_num
  · norm_num

/-- The assumptions of the third theorem can hold, and its bound cannot be lowered: if 99 gaps in a hundred promise one basis point and one promises
ten, and each keeps its promise, then the assumption holds, exactly one gap in a hundred pays the best public fee, and none is lucky. -/
example : let P : Measure ℝ := ENNReal.ofReal (99 / 100) • Measure.dirac 1 + ENNReal.ofReal (1 / 100) • Measure.dirac 10
    IsProbabilityMeasure P ∧ P.real {gap | topPromise < gap} = 1 / 100 ∧ P.real {gap | 4 * bestFee < gap} = 1 / 100
      ∧ P.real {gap | gap + 20 * overshoot < gap} = 0 := by
  have low : ¬ topPromise < 1 := by norm_num [topPromise]
  have high : topPromise < 10 := by norm_num [topPromise]
  have low' : ¬ 4 * bestFee < 1 := by norm_num [bestFee, beforeFees, afterBestFees]
  have high' : 4 * bestFee < 10 := by norm_num [bestFee, beforeFees, afterBestFees]
  have over : ¬ 20 * overshoot < 0 := by norm_num [overshoot, atMid, halfSpreads, meanPromise]
  refine ⟨⟨?_⟩, ?_, ?_, ?_⟩
  · simp only [add_apply, smul_apply, measure_univ, smul_eq_mul, mul_one]
    rw [← ENNReal.ofReal_add (by norm_num) (by norm_num)]
    norm_num
  · simp [Measure.real, indicator, low, high]
  · simp [Measure.real, indicator, low', high']
  · simp [over]

end MechanicalArbitrageOutcome
