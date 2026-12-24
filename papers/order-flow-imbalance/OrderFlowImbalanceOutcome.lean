module

public import Common
public import Mathlib.Probability.Independence.Integration

/-!
# Cont, Kukanov and Stoikov (2014) after the sample: a law that holds and pays nobody

The order flow of ten seconds explains the price change of the same ten seconds. To earn money with it, one would have to know the
flow of the next ten. The first three theorems hold for any market with such a law. They say how much it can forecast (as much as the
flow repeats itself) and when a follower gains: when what repeats is worth more than his costs. `resting_pays_iff` says when resting
orders gain, for any fills. The last two put our measured averages into these conditions.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace OrderFlowImbalanceOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- The next price change follows the next flow with the slope `β`, up to a rest that the flow of now does not foresee. Then the
flow of now forecasts the price only through the next flow: their covariance is `β` times that of the two flows. -/
theorem the_law_forecasts_only_what_repeats [IsProbabilityMeasure P] {now next rest : Ω → ℝ} (hn : MemLp now 2 P) (hx : MemLp next 2 P)
    (hr : MemLp rest 2 P) (unforeseen : cov[now, rest; P] = 0) (β : ℝ) :
    cov[now, fun ω => β * next ω + rest ω; P] = β * cov[now, next; P] := by
  have : (fun ω => β * next ω + rest ω) = (fun ω => β * next ω) + rest := rfl
  rw [this, covariance_add_right hn (hx.const_mul β) hr, covariance_const_mul_right, unforeseen, add_zero]

/-- If the next flow is balanced on average and independent of the flow of now, no rule that trades on the flow of now gains anything,
even where the law is exact and before any cost. `rule` turns the flow into a position. -/
theorem an_exact_law_can_forecast_nothing {now next : Ω → ℝ} (measurable_now : AEMeasurable now P)
    (measurable_next : AEStronglyMeasurable next P) (no_repetition : now ⟂ᵢ[P] next) (balanced : ∫ ω, next ω ∂P = 0)
    {rule : ℝ → ℝ} (measurable_rule : Measurable rule) (β : ℝ) :
    ∫ ω, rule (now ω) * (β * next ω) ∂P = 0 := by
  have apart : (fun ω => rule (now ω)) ⟂ᵢ[P] next := no_repetition.comp measurable_rule measurable_id
  have product : ∫ ω, rule (now ω) * next ω ∂P = (∫ ω, rule (now ω) ∂P) * ∫ ω, next ω ∂P :=
    apart.integral_fun_mul_eq_mul_integral (measurable_rule.comp_aemeasurable measurable_now).aestronglyMeasurable measurable_next
  have shape : (fun ω => rule (now ω) * (β * next ω)) = fun ω => β * (rule (now ω) * next ω) := by
    funext ω; ring
  rw [shape, integral_const_mul, product, balanced, mul_zero, mul_zero]

/-- **When following pays.** `position` is what the follower holds: 1 after strong buying, -1 after strong selling, 0 otherwise. Every
round trip costs `cost`. If the position does not foresee the rest of the price change, he gains on average exactly when the slope times
the flow that he caught is more than the cost of his trades. -/
theorem following_pays_iff {position next rest : Ω → ℝ} {β cost : ℝ} (trades : Integrable position P)
    (caught : Integrable (fun ω => position ω * next ω) P) (other : Integrable (fun ω => position ω * rest ω) P)
    (unforeseen : ∫ ω, position ω * rest ω ∂P = 0) :
    0 < ∫ ω, (position ω * (β * next ω + rest ω) - cost * |position ω|) ∂P
      ↔ cost * ∫ ω, |position ω| ∂P < β * ∫ ω, position ω * next ω ∂P := by
  have shape : (fun ω => position ω * (β * next ω + rest ω) - cost * |position ω|)
      = fun ω => (β * (position ω * next ω) + position ω * rest ω) - cost * |position ω| := by
    funext ω; ring
  have both : Integrable (fun ω => β * (position ω * next ω) + position ω * rest ω) P := (caught.const_mul β).add other
  rw [shape, integral_sub both (trades.abs.const_mul cost), integral_add (caught.const_mul β) other,
    integral_const_mul, integral_const_mul, unforeseen, add_zero, sub_pos]

/-- **When resting orders pay.** Fill `i` has the value `value i`; it earned `earned i` against the mid-price just before it, and later the
price stood `moved i` against it. With a rebate for every fill (a fee is a negative one) the fills together do not lose exactly when the
rebate covers the average move less the average that was earned. -/
theorem resting_pays_iff {Fill : Type*} [Fintype Fill] (value earned moved : Fill → ℝ) (rebate : ℝ) (some_value : 0 < ∑ i, value i) :
    0 ≤ ∑ i, value i * (earned i - moved i + rebate)
      ↔ (∑ i, value i * moved i) / (∑ i, value i) - (∑ i, value i * earned i) / (∑ i, value i) ≤ rebate := by
  have total : ∑ i, value i * (earned i - moved i + rebate)
      = ∑ i, value i * earned i - ∑ i, value i * moved i + rebate * ∑ i, value i := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by ring
  rw [total, ← sub_div, div_le_iff₀ some_value]
  constructor <;> intro h <;> linarith

-- measured: sides[Who = Follower of a strong imbalance, one minute][Result]
/-- Average gain at mid-prices, one minute after a strong imbalance, in basis points. -/
noncomputable def followed : ℝ := 0.407277
-- measured: sides[Who = Fee of a market order][Result]
noncomputable def marketFee : ℝ := -5

/-- Whoever follows the flow with market orders pays a fee twice. The gain is less than a twentieth of the two, before any spread. -/
theorem following_does_not_pay : followed + 2 * marketFee < 0 ∧ 20 * followed < -(2 * marketFee) := by
  constructor <;> norm_num [followed, marketFee]

-- measured: sides[Who = Resting order, any trade][Half-spread earned]
/-- What a filled resting order earns against the mid-price just before its fill, in basis points. -/
noncomputable def earnedAtFill : ℝ := 2.30873
-- measured: sides[Who = Resting order, any trade][Price moves against it]
/-- How far the price stands against it ten seconds later. -/
noncomputable def against : ℝ := 2.92938

/-- If the averages of any fills are the two that we measured, they do not lose exactly when the rebate is at least 0.62065 basis points. -/
theorem resting_needs_a_rebate {Fill : Type*} [Fintype Fill] (value earned moved : Fill → ℝ) (rebate : ℝ) (some_value : 0 < ∑ i, value i)
    (measured_earned : (∑ i, value i * earned i) / (∑ i, value i) = earnedAtFill)
    (measured_moved : (∑ i, value i * moved i) / (∑ i, value i) = against) :
    0 ≤ ∑ i, value i * (earned i - moved i + rebate) ↔ 0.62065 ≤ rebate := by
  rw [resting_pays_iff value earned moved rebate some_value, measured_earned, measured_moved]
  norm_num [earnedAtFill, against]

/-- The assumptions of the last theorem can hold: a single fill with the two averages. -/
example : ∃ value earned moved : Fin 1 → ℝ, 0 < ∑ i, value i ∧ (∑ i, value i * earned i) / (∑ i, value i) = earnedAtFill
    ∧ (∑ i, value i * moved i) / (∑ i, value i) = against :=
  ⟨fun _ => 1, fun _ => earnedAtFill, fun _ => against, by simp, by simp, by simp⟩

end OrderFlowImbalanceOutcome
