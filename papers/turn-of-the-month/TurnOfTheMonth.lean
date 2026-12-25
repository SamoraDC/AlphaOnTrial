module

public import Common
public import Mathlib.MeasureTheory.Function.L1Space.Integrable
public import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic
public import Mathlib.Probability.Distributions.Gaussian.Real
public import Mathlib.Probability.Independence.Integration

/-!
# Lakonishok and Smidt (1988): are seasonal anomalies real, and who pays for this one?

The title asks a question about evidence. Whoever looks at enough days of the month finds a good one, and the paper answers with ninety years of
prices, of which nineteen had been searched before. The first part proves why this works: the rule that was best in the old data looks better there
than it is, and new data show what it is worth, for any number of rules and any relation between them.

The second part treats the finding itself, four days that gain while the rest of the month loses. People who receive or pay money on fixed dates sell
before the end of the month and buy after it, and their trades press on the price. What the price gains while they buy, it loses on the other days,
and they pay both times.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace TurnOfTheMonth

section Search

variable {Ω Rule : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]
  [Fintype Rule] [MeasurableSpace Rule] [MeasurableSingletonClass Rule]

/-- Rules that say on which days to hold the market. `old i` is what rule `i` earned on average in the data that were searched and `new i` what it
earned in data that nobody had looked at. Both measure the same thing, so they have the same mean. The new data do not depend on the old. Rules may be
related to each other in any way, as windows of days that overlap are. -/
structure Search (P : Measure Ω) (Rule : Type*) [Fintype Rule] [MeasurableSpace Rule] where
  old : Rule → Ω → ℝ
  new : Rule → Ω → ℝ
  old_measurable : ∀ i, Measurable (old i)
  old_integrable : ∀ i, Integrable (old i) P
  new_integrable : ∀ i, Integrable (new i) P
  same_mean : ∀ i, ∫ ω, new i ω ∂P = ∫ ω, old i ω ∂P
  independent : ∀ i, IndepFun (fun ω j => old j ω) (new i) P
  /-- The rule that is reported, chosen by looking at the old results only. -/
  pick : (Rule → ℝ) → Rule
  pick_measurable : Measurable pick
  pick_best : ∀ (x : Rule → ℝ) i, x i ≤ x (pick x)

namespace Search

variable (S : Search P Rule)

/-- The rule that was best in the old data. -/
def chosen (ω : Ω) : Rule := S.pick fun j => S.old j ω

omit [IsProbabilityMeasure P] [MeasurableSingletonClass Rule] in
theorem chosen_measurable : Measurable S.chosen :=
  S.pick_measurable.comp (Measurable.of_eval S.old_measurable)

omit [IsProbabilityMeasure P] [MeasurableSingletonClass Rule] in
/-- What a chosen rule earns, as a sum over the rules that could have been chosen. -/
theorem split (gain : Rule → Ω → ℝ) :
    (fun ω => gain (S.chosen ω) ω) = fun ω => ∑ i, (S.chosen ⁻¹' {i}).indicator (gain i) ω := by
  funext ω
  rw [Finset.sum_eq_single (S.chosen ω)]
  · simp
  · intro i _ other
    exact Set.indicator_of_notMem (fun h : S.chosen ω = i => other h.symm) _
  · simp

omit [IsProbabilityMeasure P] in
theorem chosen_integrable {gain : Rule → Ω → ℝ} (integrable : ∀ i, Integrable (gain i) P) :
    Integrable (fun ω => gain (S.chosen ω) ω) P := by
  rw [S.split]
  exact integrable_finsetSum _ fun i _ => (integrable i).indicator (S.chosen_measurable (measurableSet_singleton i))

omit [IsProbabilityMeasure P] in
/-- In new data the chosen rule earns the average of the true means, weighted by how often each rule is chosen. -/
theorem new_mean : ∫ ω, S.new (S.chosen ω) ω ∂P = ∑ i, P.real (S.chosen ⁻¹' {i}) * ∫ ω, S.new i ω ∂P := by
  rw [S.split, integral_finsetSum _ fun i _ =>
    (S.new_integrable i).indicator (S.chosen_measurable (measurableSet_singleton i))]
  refine Finset.sum_congr rfl fun i _ => ?_
  have event := S.chosen_measurable (measurableSet_singleton i)
  have apart : IndepFun ((S.chosen ⁻¹' {i}).indicator fun _ => (1 : ℝ)) (S.new i) P := by
    have choice : Measurable (Set.indicator (S.pick ⁻¹' {i}) fun _ => (1 : ℝ)) :=
      measurable_const.indicator (S.pick_measurable (measurableSet_singleton i))
    exact (S.independent i).comp choice measurable_id
  have product := apart.integral_fun_mul_eq_mul_integral
    ((measurable_const.indicator event).aestronglyMeasurable) (S.new_integrable i).aestronglyMeasurable
  rw [integral_indicator_const _ event, smul_eq_mul, mul_one] at product
  rw [← product]
  refine integral_congr_ae (.of_forall fun ω => ?_)
  by_cases h : ω ∈ S.chosen ⁻¹' {i} <;> simp [h]

theorem shares : ∑ i, P.real (S.chosen ⁻¹' {i}) = 1 := by
  have one := integral_finsetSum (μ := P) univ fun i _ =>
    (integrable_const (1 : ℝ)).indicator (S.chosen_measurable (measurableSet_singleton i))
  have all := S.split fun _ _ => (1 : ℝ)
  simp only [integral_indicator_const _ (S.chosen_measurable (measurableSet_singleton _)), smul_eq_mul, mul_one] at one
  rw [← one, ← all]
  simp

omit [IsProbabilityMeasure P] in
/-- No rule has a higher mean than the chosen one shows in the old data. -/
theorem mean_le_old (i : Rule) : ∫ ω, S.old i ω ∂P ≤ ∫ ω, S.old (S.chosen ω) ω ∂P :=
  integral_mono (S.old_integrable i) (S.chosen_integrable S.old_integrable) fun ω => S.pick_best (fun j => S.old j ω) i

/-- **The best rule of a search disappoints.** On average it earns no more in new data than it showed in the old, and less if no
rule was certain to be the best. Nothing has changed in the market: only the luck that it was chosen for is missing. -/
theorem chosen_rule_disappoints :
    ∫ ω, S.new (S.chosen ω) ω ∂P ≤ ∫ ω, S.old (S.chosen ω) ω ∂P ∧
      ((∀ j, ¬ ∀ᵐ ω ∂P, ∀ i, S.old i ω ≤ S.old j ω) →
        ∫ ω, S.new (S.chosen ω) ω ∂P < ∫ ω, S.old (S.chosen ω) ω ∂P) := by
  have weighted : ∫ ω, S.old (S.chosen ω) ω ∂P = ∑ i, P.real (S.chosen ⁻¹' {i}) * ∫ ω, S.old (S.chosen ω) ω ∂P := by
    rw [← Finset.sum_mul, S.shares, one_mul]
  have below (i : Rule) : P.real (S.chosen ⁻¹' {i}) * ∫ ω, S.new i ω ∂P
      ≤ P.real (S.chosen ⁻¹' {i}) * ∫ ω, S.old (S.chosen ω) ω ∂P :=
    mul_le_mul_of_nonneg_left ((S.same_mean i).le.trans (S.mean_le_old i)) measureReal_nonneg
  refine ⟨by rw [S.new_mean, weighted]; exact Finset.sum_le_sum fun i _ => below i, fun open_race => ?_⟩
  have strict (i : Rule) : ∫ ω, S.old i ω ∂P < ∫ ω, S.old (S.chosen ω) ω ∂P := by
    refine lt_of_le_of_ne (S.mean_le_old i) fun equal => open_race i ?_
    have same := (integral_eq_iff_of_ae_le (S.old_integrable i) (S.chosen_integrable S.old_integrable)
      (.of_forall fun ω => S.pick_best (fun j => S.old j ω) i)).mp equal
    filter_upwards [same] with ω h k
    exact (S.pick_best (fun j => S.old j ω) k).trans h.ge
  obtain ⟨i, _, used⟩ : ∃ i ∈ univ, P.real (S.chosen ⁻¹' {i}) ≠ 0 :=
    Finset.exists_ne_zero_of_sum_ne_zero (by rw [S.shares]; exact one_ne_zero)
  rw [S.new_mean, weighted]
  refine Finset.sum_lt_sum (fun i _ => below i) ⟨i, mem_univ i, ?_⟩
  exact mul_lt_mul_of_pos_left ((S.same_mean i).le.trans_lt (strict i)) (lt_of_le_of_ne measureReal_nonneg used.symm)

/-- **The case the title asks about.** If no rule is worth anything, the best of them still shows a gain in the data that chose it,
as soon as two rules ever differ, and earns nothing in new data. -/
theorem useless_rules (useless : ∀ i, ∫ ω, S.old i ω ∂P = 0) (differ : ∃ i j, ¬ S.old i =ᵐ[P] S.old j) :
    0 < ∫ ω, S.old (S.chosen ω) ω ∂P ∧ ∫ ω, S.new (S.chosen ω) ω ∂P = 0 := by
  have nothing : ∫ ω, S.new (S.chosen ω) ω ∂P = 0 := by simp [S.new_mean, S.same_mean, useless]
  refine ⟨?_, nothing⟩
  rw [← nothing]
  refine S.chosen_rule_disappoints.2 fun j best => ?_
  have equal (i : Rule) : S.old i =ᵐ[P] S.old j :=
    (integral_eq_iff_of_ae_le (S.old_integrable i) (S.old_integrable j) (best.mono fun ω h => h i)).mp
      ((useless i).trans (useless j).symm)
  obtain ⟨i, k, h⟩ := differ
  exact h ((equal i).trans (equal k).symm)

end Search

/-- One rule stays out of the market and the other earns a random amount with mean zero, drawn anew in the new data. -/
noncomputable def twoRules (μ : Measure ℝ) [IsProbabilityMeasure μ] (finite : Integrable id μ) : Search (μ.prod μ) Bool where
  old i ω := if i then ω.1 else 0
  new i ω := if i then ω.2 else 0
  old_measurable i := by cases i <;> simp; fun_prop
  old_integrable i := by cases i <;> simp; exact finite.comp_fst μ
  new_integrable i := by cases i <;> simp; exact finite.comp_snd μ
  same_mean i := by
    cases i <;> simp
    rw [integral_fun_fst (fun x : ℝ => x), integral_fun_snd (fun x : ℝ => x)]
  independent i := indepFun_prod (X := fun x : ℝ => fun j : Bool => if j then x else 0) (Y := fun x : ℝ => if i then x else 0)
    (by fun_prop) (by fun_prop)
  pick x := if x false ≤ x true then true else false
  pick_measurable := Measurable.ite (measurableSet_le (measurable_pi_apply _) (measurable_pi_apply _)) measurable_const measurable_const
  pick_best x i := by by_cases h : x false ≤ x true <;> cases i <;> simp [h]; exact (not_le.mp h).le

/-- The hypotheses of all three theorems can hold together: with a normal distribution neither rule is worth anything and they differ. -/
example : ∃ S : Search ((gaussianReal 0 1).prod (gaussianReal 0 1)) Bool,
    (∀ i, ∫ ω, S.old i ω ∂((gaussianReal 0 1).prod (gaussianReal 0 1)) = 0)
      ∧ ∃ i j, ¬ S.old i =ᵐ[(gaussianReal 0 1).prod (gaussianReal 0 1)] S.old j := by
  refine ⟨twoRules _ ((memLp_id_gaussianReal 1).integrable le_rfl), fun i => ?_, true, false, fun same => ?_⟩
  · cases i
    · simp [twoRules]
    · simp only [twoRules, ite_true]
      rw [integral_fun_fst (fun x : ℝ => x), integral_id_gaussianReal, smul_zero]
  · have zero : ∀ᵐ x ∂(gaussianReal 0 1), x = 0 := by
      have pairs : ∀ᵐ ω ∂((gaussianReal 0 1).prod (gaussianReal 0 1)), ω.1 = 0 := by simpa [twoRules, Filter.EventuallyEq] using same
      have marginal := (measurePreserving_fst (μ := gaussianReal 0 1) (ν := gaussianReal 0 1)).map_eq
      rw [← marginal]
      exact (ae_map_iff measurable_fst.aemeasurable (measurableSet_singleton 0)).mpr pairs
    have none : ∀ᵐ x ∂(gaussianReal 0 1), x ≠ 0 := by
      have := nullSingletonClass_gaussianReal (μ := 0) (v := 1) one_ne_zero
      exact compl_mem_ae_iff.mpr (measure_singleton 0)
    obtain ⟨x, h, k⟩ := (zero.and none).exists
    exact k h

end Search

section Payments

/-- A month of `days` trading days. `holding t` is the number of shares that the people with fixed payment dates hold after day `t`; the dates are
known, so nothing here is a surprise. `value t` is what the price would be without them; it may move in any way. The more they hold, the higher the
price, because somebody has to be paid to hold less. After a month they are back where they were. -/
structure PaymentCycle where
  days : ℕ
  holding : ℕ → ℝ
  value : ℕ → ℝ
  pressure : ℝ → ℝ
  rises : Monotone pressure
  closes : holding days = holding 0

namespace PaymentCycle

variable (C : PaymentCycle)

/-- Price at the end of day `t`. -/
def price (t : ℕ) : ℝ := C.value t + C.pressure (C.holding t)

/-- What the market gains on the chosen days; day `t` leads from the close `t` to the close `t + 1`. -/
def gain (chosen : Finset ℕ) : ℝ := ∑ t ∈ chosen, (C.price (t + 1) - C.price t)

/-- What they pay above value when they buy and receive below value when they sell, over the month. -/
def loss : ℝ := ∑ t ∈ range C.days, (C.holding (t + 1) - C.holding t) * (C.price (t + 1) - C.value (t + 1))

/-- **Four days can earn more than the month.** Take any days, such as the four around the turn. The rest of the month loses money
exactly when the payments push the price up on these days by more than value rises on the others. -/
theorem rest_loses_iff {turn : Finset ℕ} (inside : turn ⊆ range C.days) :
    C.gain (range C.days \ turn) < 0 ↔
      ∑ t ∈ range C.days \ turn, (C.value (t + 1) - C.value t)
        < ∑ t ∈ turn, (C.pressure (C.holding (t + 1)) - C.pressure (C.holding t)) := by
  have back : ∑ t ∈ range C.days, (C.pressure (C.holding (t + 1)) - C.pressure (C.holding t)) = 0 := by
    rw [Finset.sum_range_sub fun t => C.pressure (C.holding t), C.closes, sub_self]
  rw [← Finset.sum_sdiff inside] at back
  have parts : C.gain (range C.days \ turn) = ∑ t ∈ range C.days \ turn, (C.value (t + 1) - C.value t)
      + ∑ t ∈ range C.days \ turn, (C.pressure (C.holding (t + 1)) - C.pressure (C.holding t)) := by
    rw [gain, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun t _ => by simp only [price]; ring
  rw [parts]
  constructor <;> intro h <;> linarith

/-- One trade costs at least the area under the pressure between the two holdings. -/
theorem area_le_trade {f : ℝ → ℝ} (rises : Monotone f) (a b : ℝ) : ∫ x in a..b, f x ≤ (b - a) * f b := by
  rcases le_total a b with h | h
  · have := intervalIntegral.integral_mono_on h (rises.intervalIntegrable (μ := volume)) (intervalIntegrable_const (c := f b))
      fun x hx => rises hx.2
    simpa using this
  · have := intervalIntegral.integral_mono_on h (intervalIntegrable_const (c := f b)) (rises.intervalIntegrable (μ := volume))
      fun x hx => rises hx.1
    rw [intervalIntegral.integral_symm]
    simp only [intervalIntegral.integral_const, smul_eq_mul] at this
    linarith

/-- A trade costs strictly more when the price really moves with it. -/
theorem area_lt_trade {f : ℝ → ℝ} (rises : StrictMono f) {a b : ℝ} (trade : a ≠ b) : ∫ x in a..b, f x < (b - a) * f b := by
  have whole : (∫ x in a..(a + b) / 2, f x) + ∫ x in (a + b) / 2..b, f x = ∫ x in a..b, f x :=
    intervalIntegral.integral_add_adjacent_intervals (rises.monotone.intervalIntegrable (μ := volume)) (rises.monotone.intervalIntegrable (μ := volume))
  have first := area_le_trade rises.monotone a ((a + b) / 2)
  have second := area_le_trade rises.monotone ((a + b) / 2) b
  have gap : 0 < ((a + b) / 2 - a) * (f b - f ((a + b) / 2)) := by
    rcases lt_or_gt_of_ne trade with h | h
    · exact mul_pos (by linarith) (sub_pos.mpr (rises (by linarith)))
    · exact mul_pos_of_neg_of_neg (by linarith) (sub_neg.mpr (rises (by linarith)))
  nlinarith [whole, first, second, gap]

/-- **Who pays.** The people with fixed dates never gain from their timing, whatever happens to value and however they spread their trades, and they
lose if they trade at all and every trade moves the price. The traders on the other side receive exactly this loss. -/
theorem payers_lose : 0 ≤ C.loss ∧ (StrictMono C.pressure → (∃ t < C.days, C.holding t ≠ C.holding (t + 1)) → 0 < C.loss) := by
  have areas : ∑ t ∈ range C.days, ∫ x in C.holding t..C.holding (t + 1), C.pressure x = 0 := by
    rw [intervalIntegral.sum_integral_adjacent_intervals fun t _ => C.rises.intervalIntegrable (μ := volume), C.closes,
      intervalIntegral.integral_same]
  have trade (t : ℕ) : (C.holding (t + 1) - C.holding t) * (C.price (t + 1) - C.value (t + 1))
      = (C.holding (t + 1) - C.holding t) * C.pressure (C.holding (t + 1)) := by simp only [price]; ring
  simp only [loss, trade]
  rw [← areas]
  refine ⟨Finset.sum_le_sum fun t _ => area_le_trade C.rises _ _, fun moves ⟨t, day, trades⟩ => ?_⟩
  exact Finset.sum_lt_sum (fun t _ => area_le_trade C.rises _ _) ⟨t, mem_range.mpr day, area_lt_trade moves trades⟩

/-- When every share moves the price by the same `impact`, the loss is half the impact times the sum of the squared trades:
the same total in smaller pieces on more days costs less. -/
theorem loss_of_linear_pressure {impact : ℝ} (linear : ∀ x, C.pressure x = impact * x) :
    C.loss = impact / 2 * ∑ t ∈ range C.days, (C.holding (t + 1) - C.holding t) ^ 2 := by
  have squares : ∑ t ∈ range C.days, (C.holding (t + 1) ^ 2 - C.holding t ^ 2) = 0 := by
    rw [Finset.sum_range_sub fun t => C.holding t ^ 2, C.closes, sub_self]
  have rewrite_loss : C.loss = ∑ t ∈ range C.days, (impact / 2 * (C.holding (t + 1) - C.holding t) ^ 2
      + impact / 2 * (C.holding (t + 1) ^ 2 - C.holding t ^ 2)) :=
    Finset.sum_congr rfl fun t _ => by simp only [price, linear]; ring
  rw [rewrite_loss, Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum, squares]
  ring

end PaymentCycle

/-- Such a month exists: one share bought on the first day and sold on the second. The first day gains 1, the second loses 1, and
the payers lose 1. -/
example : ∃ C : PaymentCycle, C.gain {0} = 1 ∧ C.gain (range C.days \ {0}) = -1 ∧ C.loss = 1 := by
  refine ⟨⟨2, fun t => if t = 1 then 1 else 0, fun _ => 0, id, monotone_id, by simp⟩, ?_, ?_, ?_⟩
  · simp [PaymentCycle.gain, PaymentCycle.price]
  · have rest : range 2 \ {0} = {1} := by decide
    simp [PaymentCycle.gain, PaymentCycle.price, rest]
  · simp [PaymentCycle.loss, PaymentCycle.price]

end Payments

end TurnOfTheMonth
