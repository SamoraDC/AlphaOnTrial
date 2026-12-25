module

public import Common
public import Mathlib.Probability.Independence.Integration
public import Mathlib.Tactic.LinearCombination

/-!
# Faber (2007): when does leaving the market now and then raise the Sharpe ratio?

A rule holds stocks in some months, the event `A`, and bills in the others. `R` is the return of stocks above bills in the month after the decision.
The paper shows that such a rule is calmer than the market and has the higher Sharpe ratio. Being out in a part of the months makes every rule calmer,
even one that tosses a coin. The question is what the signal must know for the Sharpe ratio to rise. Nothing is assumed about the shape of the
distribution or about how one month is related to the next.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace MovingAverageTiming

variable {Ω : Type*} [MeasurableSpace Ω] (μ : Measure Ω)

/-- What the rule earns above bills: the return of stocks in the months in `A`, nothing in the others. -/
noncomputable def rule (A : Set Ω) (R : Ω → ℝ) : Ω → ℝ := A.indicator R

/-- Average return above bills over its standard deviation. -/
noncomputable def sharpe (X : Ω → ℝ) : ℝ := (∫ ω, X ω ∂μ) / √(Var[X; μ])

/-- The signal is empty: the average return and the average squared return are the same in the months in `A` as in all months. -/
structure Empty (A : Set Ω) (R : Ω → ℝ) : Prop where
  mean : ∫ ω in A, R ω ∂μ = μ.real A * ∫ ω, R ω ∂μ
  square : ∫ ω in A, R ω ^ 2 ∂μ = μ.real A * ∫ ω, R ω ^ 2 ∂μ

/-- The signal forecasts only volatility: the average return `m` is the same inside and outside, while the variance is `v` in the
months in `A` and `w` in the others. An example: `R = m + s Z` with a shock `Z` of mean zero and variance one that is independent
of `A`, and `s ^ 2` equal to `v` in the months in `A` and to `w` in the others. -/
structure OnlyVolatility (A : Set Ω) (R : Ω → ℝ) (m v w : ℝ) : Prop where
  mean_in : ∫ ω in A, R ω ∂μ = μ.real A * m
  mean_out : ∫ ω in Aᶜ, R ω ∂μ = (1 - μ.real A) * m
  square_in : ∫ ω in A, R ω ^ 2 ∂μ = μ.real A * (v + m ^ 2)
  square_out : ∫ ω in Aᶜ, R ω ^ 2 ∂μ = (1 - μ.real A) * (w + m ^ 2)

variable {μ} [IsProbabilityMeasure μ] {A : Set Ω} {R : Ω → ℝ}

omit [IsProbabilityMeasure μ] in
/-- A signal that is independent of the next return, such as a coin, is empty. -/
theorem empty_of_independent (hA : MeasurableSet A) (hR : Measurable R) (free : IndepFun (A.indicator (1 : Ω → ℝ)) R μ) :
    Empty μ A R := by
  have one : Measurable (A.indicator (1 : Ω → ℝ)) := measurable_one.indicator hA
  have share : ∫ ω, A.indicator (1 : Ω → ℝ) ω ∂μ = μ.real A := integral_indicator_one hA
  have split (f : Ω → ℝ) : ∫ ω in A, f ω ∂μ = ∫ ω, A.indicator (1 : Ω → ℝ) ω * f ω ∂μ := by
    rw [← integral_indicator hA]
    refine integral_congr_ae (Filter.Eventually.of_forall fun ω => ?_)
    by_cases h : ω ∈ A <;> simp [h]
  constructor
  · rw [split, ← share]
    exact free.integral_fun_mul_eq_mul_integral one.aestronglyMeasurable hR.aestronglyMeasurable
  · rw [split, ← share]
    exact (free.comp measurable_id (measurable_id.pow_const 2)).integral_fun_mul_eq_mul_integral
      one.aestronglyMeasurable (hR.pow_const 2).aestronglyMeasurable

omit [IsProbabilityMeasure μ] in
theorem mean_rule (hA : MeasurableSet A) : ∫ ω, rule A R ω ∂μ = ∫ ω in A, R ω ∂μ := integral_indicator hA

/-- Variance of the rule: only the months in `A` count. -/
theorem variance_rule (hA : MeasurableSet A) (hR : MemLp R 2 μ) :
    Var[rule A R; μ] = (∫ ω in A, R ω ^ 2 ∂μ) - (∫ ω in A, R ω ∂μ) ^ 2 := by
  have squares : ∫ ω, rule A R ω ^ 2 ∂μ = ∫ ω in A, R ω ^ 2 ∂μ := by
    rw [← integral_indicator hA]
    refine integral_congr_ae (Filter.Eventually.of_forall fun ω => ?_)
    by_cases h : ω ∈ A <;> simp [rule, h]
  rw [variance_eq_sub (X := rule A R) (hR.indicator hA.nullMeasurableSet), mean_rule hA, ← squares]
  rfl

theorem variance_market (hR : MemLp R 2 μ) : Var[R; μ] = (∫ ω, R ω ^ 2 ∂μ) - (∫ ω, R ω ∂μ) ^ 2 := by
  rw [variance_eq_sub hR]
  rfl

/-- Variance of a rule with an empty signal: the share of the market's variance, and a little for jumping in and out. -/
theorem variance_of_an_empty_signal (hA : MeasurableSet A) (hR : MemLp R 2 μ) (empty : Empty μ A R) :
    Var[rule A R; μ] = μ.real A * Var[R; μ] + μ.real A * (1 - μ.real A) * (∫ ω, R ω ∂μ) ^ 2 := by
  rw [variance_rule hA hR, variance_market hR, empty.mean, empty.square]
  ring

/-- **What an empty signal does.** The Sharpe ratio is multiplied by the square root of the share of time invested, and is slightly lower still. -/
theorem sharpe_of_an_empty_signal (hA : MeasurableSet A) (hR : MemLp R 2 μ) (empty : Empty μ A R)
    (sometimes_in : 0 < μ.real A) (risky : 0 < Var[R; μ]) :
    sharpe μ (rule A R) = sharpe μ R * √(μ.real A / (1 + (1 - μ.real A) * sharpe μ R ^ 2)) := by
  have most : μ.real A ≤ 1 := measureReal_le_one
  unfold sharpe
  rw [variance_of_an_empty_signal hA hR empty, mean_rule hA, empty.mean]
  generalize (∫ ω, R ω ∂μ) = m
  generalize Var[R; μ] = V at *
  generalize μ.real A = p at *
  have more : 0 < 1 + (1 - p) * (m / √V) ^ 2 := by nlinarith [mul_nonneg (sub_nonneg.mpr most) (sq_nonneg (m / √V))]
  have factor : p * V + p * (1 - p) * m ^ 2 = V * (p * (1 + (1 - p) * (m / √V) ^ 2)) := by
    rw [div_pow, Real.sq_sqrt risky.le]
    field_simp
  rw [factor, Real.sqrt_mul risky.le, Real.sqrt_mul sometimes_in.le, Real.sqrt_div sometimes_in.le]
  have hV := Real.sqrt_pos.mpr risky
  have hp := Real.sqrt_pos.mpr sometimes_in
  have hq := Real.sqrt_pos.mpr more
  generalize √(1 + (1 - p) * (m / √V) ^ 2) = q at *
  have square : √p * √p = p := Real.mul_self_sqrt sometimes_in.le
  field_simp
  linear_combination (-m) * square

/-- **Calmer, and worse.** A rule with an empty signal has less volatility than the market and the lower Sharpe ratio, whenever
stocks beat bills on average. The last assumption says that the average monthly gain is smaller than one standard deviation. -/
theorem empty_signal_loses (hA : MeasurableSet A) (hR : MemLp R 2 μ) (empty : Empty μ A R) (sometimes_in : 0 < μ.real A)
    (sometimes_out : μ.real A < 1) (stocks_pay : 0 < ∫ ω, R ω ∂μ) (moderate : (∫ ω, R ω ∂μ) ^ 2 < Var[R; μ]) :
    Var[rule A R; μ] < Var[R; μ] ∧ sharpe μ (rule A R) < sharpe μ R := by
  have risky : 0 < Var[R; μ] := lt_of_le_of_lt (sq_nonneg _) moderate
  have out : 0 < 1 - μ.real A := by linarith
  constructor
  · rw [variance_of_an_empty_signal hA hR empty]
    have small : μ.real A * (∫ ω, R ω ∂μ) ^ 2 < Var[R; μ] := by nlinarith [sq_nonneg (∫ ω, R ω ∂μ)]
    nlinarith [mul_pos out (sub_pos.mpr small)]
  · have positive : 0 < sharpe μ R := div_pos stocks_pay (Real.sqrt_pos.mpr risky)
    have more : 1 < 1 + (1 - μ.real A) * sharpe μ R ^ 2 := by nlinarith [mul_pos out (pow_pos positive 2)]
    rw [sharpe_of_an_empty_signal hA hR empty sometimes_in risky]
    refine mul_lt_of_lt_one_right positive ((Real.sqrt_lt' one_pos).mpr ?_)
    rw [one_pow, div_lt_one (by linarith)]
    linarith

/-- **What a volatility signal must know.** If the average return is the same inside and outside, the rule has the higher Sharpe
ratio exactly when the variance outside exceeds `1 + 1 / p` times the variance inside, plus the squared average over `p`, where `p`
is the share of time invested. With `p = 0.7` that is 2.4 times the variance, or 1.6 times the volatility. -/
theorem volatility_signal_wins_iff (hA : MeasurableSet A) (hR : MemLp R 2 μ) {m v w : ℝ} (only : OnlyVolatility μ A R m v w)
    (sometimes_in : 0 < μ.real A) (sometimes_out : μ.real A < 1) (stocks_pay : 0 < m) (risky_in : 0 < v) (risky_out : 0 ≤ w) :
    sharpe μ R < sharpe μ (rule A R) ↔ (1 + 1 / μ.real A) * v + m ^ 2 / μ.real A < w := by
  have square : Integrable (fun ω => R ω ^ 2) μ := hR.integrable_sq
  have whole : ∫ ω, R ω ∂μ = m := by
    rw [← integral_add_compl hA (hR.integrable one_le_two), only.mean_in, only.mean_out]
    ring
  have market : Var[R; μ] = μ.real A * v + (1 - μ.real A) * w := by
    rw [variance_market hR, whole, ← integral_add_compl hA square, only.square_in, only.square_out]
    ring
  have timed : Var[rule A R; μ] = μ.real A * v + μ.real A * (1 - μ.real A) * m ^ 2 := by
    rw [variance_rule hA hR, only.mean_in, only.square_in]
    ring
  unfold sharpe
  rw [market, timed, whole, mean_rule hA, only.mean_in]
  generalize μ.real A = p at *
  have out : 0 < 1 - p := by linarith
  have hV : 0 < p * v + (1 - p) * w := by nlinarith [mul_pos sometimes_in risky_in, mul_nonneg out.le risky_out]
  have hT : 0 < p * v + p * (1 - p) * m ^ 2 := by
    nlinarith [mul_pos sometimes_in risky_in, mul_nonneg (mul_pos sometimes_in out).le (sq_nonneg m)]
  have roots : m / √(p * v + (1 - p) * w) < p * m / √(p * v + p * (1 - p) * m ^ 2)
      ↔ √(p * v + p * (1 - p) * m ^ 2) < p * √(p * v + (1 - p) * w) := by
    rw [div_lt_div_iff₀ (Real.sqrt_pos.mpr hV) (Real.sqrt_pos.mpr hT), mul_comm p m, mul_assoc m p]
    exact mul_lt_mul_iff_right₀ stocks_pay
  have squares : √(p * v + p * (1 - p) * m ^ 2) < p * √(p * v + (1 - p) * w)
      ↔ p * v + p * (1 - p) * m ^ 2 < p ^ 2 * (p * v + (1 - p) * w) := by
    rw [Real.sqrt_lt' (mul_pos sometimes_in (Real.sqrt_pos.mpr hV)), mul_pow, Real.sq_sqrt hV.le]
  have factor : p ^ 2 * (p * v + (1 - p) * w) - (p * v + p * (1 - p) * m ^ 2)
      = p ^ 2 * (1 - p) * (w - ((1 + 1 / p) * v + m ^ 2 / p)) := by
    field_simp
    ring
  rw [roots, squares, ← sub_pos, factor, mul_pos_iff_of_pos_left (mul_pos (pow_pos sometimes_in 2) out), sub_pos]

end MovingAverageTiming
