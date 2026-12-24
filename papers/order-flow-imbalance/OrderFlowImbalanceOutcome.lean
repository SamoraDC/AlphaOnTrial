module

public import Common

/-!
# Cont, Kukanov and Stoikov (2014) after the sample: a law that holds and pays nobody

The order flow of ten seconds explains the price change of the same ten seconds. To earn money with it, one would have to know the
flow of the next ten. The first theorem says how much the law can forecast: as much as the flow repeats itself, and nothing if it does not. The
other two put the measured gains of the two ways to trade beside their costs.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace OrderFlowImbalanceOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- The next price change follows the next flow with the slope `β`, up to a rest that the flow of now does not foresee. Then the
flow of now forecasts the price only through the next flow: their covariance is `β` times that of the two flows. -/
theorem the_law_forecasts_only_what_repeats [IsProbabilityMeasure P] {now next rest : Ω → ℝ} (hn : MemLp now 2 P) (hx : MemLp next 2 P) (hr : MemLp rest 2 P)
    (unforeseen : cov[now, rest; P] = 0) (β : ℝ) : cov[now, fun ω => β * next ω + rest ω; P] = β * cov[now, next; P] := by
  have : (fun ω => β * next ω + rest ω) = (fun ω => β * next ω) + rest := rfl
  rw [this, covariance_add_right hn (hx.const_mul β) hr, covariance_const_mul_right, unforeseen, add_zero]

/-- If the flow does not repeat itself the forecast is worth nothing, even where the law is exact. -/
theorem an_exact_law_can_forecast_nothing {now next : Ω → ℝ} (no_repetition : cov[now, next; P] = 0) (β : ℝ) : cov[now, fun ω => β * next ω; P] = 0 := by
  rw [covariance_const_mul_right, no_repetition, mul_zero]

-- measured: sides[Who = Follower of a strong imbalance, one minute][Result]
/-- Average gain at mid-prices, one minute after a strong imbalance, in basis points. -/
noncomputable def followed : ℝ := 0.407277
-- measured: sides[Who = Fee of a market order][Result]
noncomputable def marketFee : ℝ := -5

/-- Whoever follows the flow with market orders pays a fee twice. The gain is less than a twentieth of the two, before any spread. -/
theorem following_does_not_pay : followed + 2 * marketFee < 0 ∧ 20 * followed < -(2 * marketFee) := by
  constructor <;> norm_num [followed, marketFee]

-- measured: sides[Who = Resting order, any trade][Half-spread earned]
/-- What a filled resting order earns against the mid-price of its moment, in basis points. -/
noncomputable def halfSpread : ℝ := 2.30873
-- measured: sides[Who = Resting order, any trade][Price moves against it]
/-- How far the price has moved against it ten seconds later. -/
noncomputable def against : ℝ := 2.92938

/-- A resting order loses exactly when the price moves against it by more than the half-spread and the rebate, if there is one. Here it
moved by more than the half-spread, and a rebate of at least 0.62 basis points would have been needed. -/
theorem resting_needs_a_rebate {rebate : ℝ} : 0 ≤ halfSpread - against + rebate ↔ 0.62065 ≤ rebate := by
  constructor <;> intro h <;> norm_num [halfSpread, against] at h ⊢ <;> linarith

end OrderFlowImbalanceOutcome
