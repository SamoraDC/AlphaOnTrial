module

public import Common
public import Mathlib.Probability.Moments.Variance

/-!
# Faber (2007) after the sample: what a storm must pay to be worth sitting through

The rule left stocks in the wild months again, and in the later data those months earned more than before, though this may be chance. Whether
leaving raises the Sharpe ratio depends on two things only: by what share the months outside raise the average return, and by what share they
raise the average square. The first file had the special case in
which stocks earn the same on average inside and outside. Here nothing is assumed about the averages.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace MovingAverageTimingOutcome

variable {Ω : Type*} [MeasurableSpace Ω]

/-- Average return above bills over its standard deviation. -/
noncomputable def sharpe (μ : Measure Ω) (X : Ω → ℝ) : ℝ := (∫ ω, X ω ∂μ) / √(Var[X; μ])

theorem ratio_lt_iff {x y p q : ℝ} (hx : 0 < x) (hy : 0 < y) (hp : 0 < p) (hq : 0 < q) : x / √p < y / √q ↔ x ^ 2 * q < y ^ 2 * p := by
  rw [div_lt_div_iff₀ (Real.sqrt_pos.2 hp) (Real.sqrt_pos.2 hq),
    ← pow_lt_pow_iff_left₀ (by positivity) (by positivity) two_ne_zero, mul_pow, mul_pow, Real.sq_sqrt hq.le, Real.sq_sqrt hp.le]

/-- What stocks must earn outside, on paper: `m` and `v` are what the months inside and outside add to the average return, `a` and `b` what
they add to the average square. -/
def LeavingPays (m v a b : ℝ) : Prop := (1 + v / m) ^ 2 < 1 + b / a

variable {μ : Measure Ω} [IsProbabilityMeasure μ]

/-- **When leaving pays.** `inside` is the return of stocks in the months in which the rule holds them and zero in the others, `outside`
the return in the other months and zero otherwise. The rule earns `inside`, buy and hold earns the sum. The rule has the higher Sharpe ratio
exactly when the months outside raise the square of the average return by a smaller share than the average square of the returns. -/
theorem leaving_pays_iff {inside outside : Ω → ℝ} (hi : MemLp inside 2 μ) (ho : MemLp outside 2 μ)
    (never_both : ∀ ω, inside ω * outside ω = 0) (gain : 0 < ∫ ω, inside ω ∂μ) (still : 0 < (∫ ω, inside ω ∂μ) + ∫ ω, outside ω ∂μ)
    (risky : 0 < Var[inside; μ]) (risky_both : 0 < Var[inside + outside; μ]) :
    sharpe μ (inside + outside) < sharpe μ inside ↔
      LeavingPays (∫ ω, inside ω ∂μ) (∫ ω, outside ω ∂μ) (∫ ω, inside ω ^ 2 ∂μ) (∫ ω, outside ω ^ 2 ∂μ) := by
  have mean : ∫ ω, (inside + outside) ω ∂μ = (∫ ω, inside ω ∂μ) + ∫ ω, outside ω ∂μ :=
    integral_add (hi.integrable one_le_two) (ho.integrable one_le_two)
  have square : ∫ ω, (inside + outside) ω ^ 2 ∂μ = (∫ ω, inside ω ^ 2 ∂μ) + ∫ ω, outside ω ^ 2 ∂μ := by
    rw [← integral_add hi.integrable_sq ho.integrable_sq]
    refine integral_congr_ae (Filter.Eventually.of_forall fun ω => ?_)
    have := never_both ω
    simp only [Pi.add_apply]; linear_combination 2 * this
  have var_in : Var[inside; μ] = (∫ ω, inside ω ^ 2 ∂μ) - (∫ ω, inside ω ∂μ) ^ 2 := by rw [variance_eq_sub hi]; rfl
  have var_all : Var[inside + outside; μ] =
      (∫ ω, inside ω ^ 2 ∂μ) + (∫ ω, outside ω ^ 2 ∂μ) - ((∫ ω, inside ω ∂μ) + ∫ ω, outside ω ∂μ) ^ 2 := by
    rw [variance_eq_sub (hi.add ho), ← square, ← mean]; rfl
  rw [var_in] at risky
  rw [var_all] at risky_both
  rw [sharpe, sharpe, mean, var_in, var_all, ratio_lt_iff still gain risky_both risky, LeavingPays]
  generalize (∫ ω, inside ω ∂μ) = m at *
  generalize (∫ ω, outside ω ∂μ) = v at *
  generalize (∫ ω, inside ω ^ 2 ∂μ) = a at *
  generalize (∫ ω, outside ω ^ 2 ∂μ) = b at *
  have some : 0 < a := by nlinarith [sq_nonneg m]
  have left : (1 + v / m) ^ 2 = (m + v) ^ 2 / m ^ 2 := by field_simp
  have right : 1 + b / a = (a + b) / a := by field_simp
  rw [left, right, div_lt_div_iff₀ (by positivity) some]
  constructor <;> intro h <;> nlinarith

/-- **A storm that pays nothing or less is always worth leaving**, however mild it is. In our data this holds from 1900 to 1925, where prices are
averages of the month; from 1926 to 2005 the months outside paid a little. -/
theorem unpaid_storms_are_worth_leaving {m v a b : ℝ} (gain : 0 < m) (still : 0 < m + v) (unpaid : v ≤ 0) (some : 0 < a) (wild : 0 < b) :
    LeavingPays m v a b := by
  have low : 0 ≤ 1 + v / m := by
    have : 1 + v / m = (m + v) / m := by field_simp
    rw [this]; positivity
  have high : 1 + v / m ≤ 1 := by linarith [div_nonpos_of_nonpos_of_nonneg unpaid gain.le]
  have more : 0 < b / a := by positivity
  unfold LeavingPays
  nlinarith

/-- What months with the average return `r` and the yearly volatility `s`, both in percent, add when they are the share `q` of all months. -/
noncomputable def toMean (q r : ℝ) : ℝ := q * r
noncomputable def toSquare (q r s : ℝ) : ℝ := q * (s ^ 2 / 12 + r ^ 2)

-- measured: in_and_out[Asset = US stocks, 1926 to 2005][Later: Time in %]
noncomputable def timeIn : ℝ := 80
-- measured: in_and_out[Asset = US stocks, 1926 to 2005][Later: Return in]
noncomputable def returnIn : ℝ := 0.807326
-- measured: in_and_out[Asset = US stocks, 1926 to 2005][Later: Return out]
noncomputable def returnOut : ℝ := 0.991538
-- measured: in_and_out[Asset = US stocks, 1926 to 2005][Later: Volatility in]
noncomputable def volatilityIn : ℝ := 11.8133
-- measured: in_and_out[Asset = US stocks, 1926 to 2005][Later: Volatility out]
noncomputable def volatilityOut : ℝ := 24.2108

/-- US stocks since 2006, when the months outside earn `r` percent a month above bills. -/
def LaterYears (r : ℝ) : Prop :=
  LeavingPays (toMean (timeIn / 100) returnIn) (toMean (1 - timeIn / 100) r)
    (toSquare (timeIn / 100) returnIn volatilityIn) (toSquare (1 - timeIn / 100) r volatilityOut)

/-- **What the storms would have had to pay.** With the measured averages, taken as the true ones, the rule is on the paying side. Had the months outside earned
1.4 percent instead of 0.99, buy and hold would have had the higher Sharpe ratio. -/
theorem later_storms_were_nearly_paid_enough : LaterYears returnOut ∧ ¬ LaterYears 1.4 := by
  constructor <;> norm_num [LaterYears, LeavingPays, toMean, toSquare, timeIn, returnIn, returnOut, volatilityIn, volatilityOut]

end MovingAverageTimingOutcome
