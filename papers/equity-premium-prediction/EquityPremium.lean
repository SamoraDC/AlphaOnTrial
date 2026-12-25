module

public import Mathlib.MeasureTheory.Function.L2Space
public import Mathlib.Probability.Distributions.Gaussian.Real
public import Mathlib.Probability.HasLawExists
public import Mathlib.Probability.Independence.Integration

/-!
# Welch and Goyal (2008): when does a fitted line forecast better than the past average?

The paper compares two forecasts of the equity premium of a year. One is the average of all earlier
years. The other is equation (1), a line in one predictor, fitted by least squares to the same earlier
years. This file computes the expected gain of the line exactly, for any number of years, and proves
the diagnosis of the paper (page 1464): if the relation is stable, more years never turn an expected
winner into an expected loser, so a line that is expected to win early and to lose late has changed.

Year `t` has the premium `y t` and the predictor `x t`, which was known before the year began.
-/

@[expose] public section

open MeasureTheory Finset ProbabilityTheory

namespace EquityPremium

/-! ## The two forecasts -/

/-- Average of the years before `T`: the forecast of somebody who ignores every predictor. -/
noncomputable def average (T : ℕ) (x : ℕ → ℝ) : ℝ := (∑ t ∈ range T, x t) / T

/-- How much a predictor has moved in the years before `T`: the sum of its squared distances from its average. -/
noncomputable def spread (T : ℕ) (x : ℕ → ℝ) : ℝ := ∑ t ∈ range T, (x t - average T x) ^ 2

/-- Slope of the least-squares line through the years before `T`. -/
noncomputable def fittedSlope (T : ℕ) (x y : ℕ → ℝ) : ℝ :=
  (∑ t ∈ range T, (x t - average T x) * y t) / spread T x

/-- The least-squares line through the years before `T`, where the predictor stands at `now`. -/
noncomputable def line (T : ℕ) (x y : ℕ → ℝ) (now : ℝ) : ℝ :=
  average T y + fittedSlope T x y * (now - average T x)

/-- How much better the line fits the years before `T` than their average does: the in-sample evidence. -/
noncomputable def fitGain (T : ℕ) (x y : ℕ → ℝ) : ℝ :=
  ∑ t ∈ range T, (y t - average T y) ^ 2 - ∑ t ∈ range T, (y t - line T x y (x t)) ^ 2

/-- Variance of what the line leaves unexplained, corrected for its two fitted numbers. -/
noncomputable def residualVariance (T : ℕ) (x y : ℕ → ℝ) : ℝ :=
  (∑ t ∈ range T, (y t - line T x y (x t)) ^ 2) / (T - 2)

/-- The adjusted R² of the fit, the in-sample column of Table 1. -/
noncomputable def adjustedFit (T : ℕ) (x y : ℕ → ℝ) : ℝ := 1 - residualVariance T x y / (spread T y / (T - 1))

theorem years_ne_zero {T : ℕ} {x : ℕ → ℝ} (moved : 0 < spread T x) : (T : ℝ) ≠ 0 := by
  rcases Nat.eq_zero_or_pos T with h | h
  · subst h; simp [spread] at moved
  · exact Nat.cast_ne_zero.mpr h.ne'

theorem sum_distances (T : ℕ) (x : ℕ → ℝ) : ∑ t ∈ range T, (x t - average T x) = 0 := by
  rcases Nat.eq_zero_or_pos T with h | h
  · subst h; simp
  · have : (T : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr h.ne'
    simp only [sum_sub_distrib, sum_const, card_range, nsmul_eq_mul, average]
    field_simp
    ring

/-- Squared distances are smallest around the average. -/
theorem spread_le (T : ℕ) (x : ℕ → ℝ) (c : ℝ) : spread T x ≤ ∑ t ∈ range T, (x t - c) ^ 2 := by
  have split : ∑ t ∈ range T, (x t - c) ^ 2 = spread T x + T * (average T x - c) ^ 2 := by
    have (t : ℕ) : (x t - c) ^ 2 = (x t - average T x) ^ 2 + 2 * (average T x - c) * (x t - average T x)
        + (average T x - c) ^ 2 := by ring
    simp only [this, sum_add_distrib, ← mul_sum, sum_distances, spread, sum_const, card_range, nsmul_eq_mul]
    ring
  rw [split]
  have := mul_nonneg (Nat.cast_nonneg (α := ℝ) T) (sq_nonneg (average T x - c))
  linarith

/-- More years never make the predictor's record less varied. -/
theorem spread_mono {S T : ℕ} (h : S ≤ T) (x : ℕ → ℝ) : spread S x ≤ spread T x :=
  (spread_le S x (average T x)).trans (sum_le_sum_of_subset_of_nonneg (range_mono h) fun _ _ _ => sq_nonneg _)

theorem sum_products {T : ℕ} {x : ℕ → ℝ} (moved : 0 < spread T x) (y : ℕ → ℝ) :
    ∑ t ∈ range T, (x t - average T x) * (y t - average T y) = fittedSlope T x y * spread T x := by
  have (t : ℕ) : (x t - average T x) * (y t - average T y)
      = (x t - average T x) * y t - average T y * (x t - average T x) := by ring
  rw [sum_congr rfl fun t _ => this t, sum_sub_distrib, ← mul_sum, sum_distances, mul_zero, sub_zero, fittedSlope,
    div_mul_cancel₀ _ moved.ne']

/-- `line` is what its name says: no other straight line fits the past years better. -/
theorem least_squares {T : ℕ} {x : ℕ → ℝ} (moved : 0 < spread T x) (y : ℕ → ℝ) (constant slope : ℝ) :
    ∑ t ∈ range T, (y t - line T x y (x t)) ^ 2 ≤ ∑ t ∈ range T, (y t - (constant + slope * x t)) ^ 2 := by
  set b := fittedSlope T x y with hb
  set k := average T y - constant - slope * average T x with hk
  have split : ∑ t ∈ range T, (y t - (constant + slope * x t)) ^ 2 = ∑ t ∈ range T, (y t - line T x y (x t)) ^ 2
      + ∑ t ∈ range T, (k + (b - slope) * (x t - average T x)) ^ 2 + 2 * k * ∑ t ∈ range T, (y t - average T y)
      - 2 * k * b * ∑ t ∈ range T, (x t - average T x)
      + 2 * (b - slope) * ∑ t ∈ range T, (x t - average T x) * (y t - average T y)
      - 2 * (b - slope) * b * ∑ t ∈ range T, (x t - average T x) ^ 2 := by
    simp only [mul_sum, ← sum_add_distrib, ← sum_sub_distrib]
    exact sum_congr rfl fun t _ => by simp only [line, ← hb, hk]; ring
  rw [split, sum_distances, sum_distances, sum_products moved, ← hb, ← spread]
  have := sum_nonneg (s := range T) fun t _ => sq_nonneg (k + (b - slope) * (x t - average T x))
  linarith

/-- In the sample the line always wins, by the squared slope times the spread of the predictor. -/
theorem fitGain_eq {T : ℕ} {x : ℕ → ℝ} (moved : 0 < spread T x) (y : ℕ → ℝ) :
    fitGain T x y = fittedSlope T x y ^ 2 * spread T x := by
  have split : ∑ t ∈ range T, (y t - line T x y (x t)) ^ 2 = ∑ t ∈ range T, (y t - average T y) ^ 2
      - 2 * fittedSlope T x y * ∑ t ∈ range T, (x t - average T x) * (y t - average T y)
      + fittedSlope T x y ^ 2 * ∑ t ∈ range T, (x t - average T x) ^ 2 := by
    simp only [mul_sum, ← sum_add_distrib, ← sum_sub_distrib]
    exact sum_congr rfl fun t _ => by simp only [line]; ring
  rw [fitGain, split, sum_products moved, show ∑ t ∈ range T, (x t - average T x) ^ 2 = spread T x from rfl]
  ring

/-- The adjusted R² of Table 1 is positive exactly when the fitted slope is larger than its own estimated standard
error. Compare `line_wins_iff`: the forecast puts the same question to the true slope. -/
theorem adjustedFit_pos_iff {T : ℕ} {x y : ℕ → ℝ} (moved : 0 < spread T x) (varied : 0 < spread T y) (years : 2 < T) :
    0 < adjustedFit T x y ↔ residualVariance T x y / spread T x < fittedSlope T x y ^ 2 := by
  have two : (0 : ℝ) < T - 2 := by
    have : (2 : ℝ) < T := by exact_mod_cast years
    linarith
  have one : (0 : ℝ) < T - 1 := by linarith
  have parts := fitGain_eq moved y
  rw [fitGain, ← spread] at parts
  set left := ∑ t ∈ range T, (y t - line T x y (x t)) ^ 2 with hleft
  rw [adjustedFit, residualVariance, ← hleft, sub_pos, div_lt_one (div_pos varied one), div_lt_div_iff₀ two one,
    div_lt_iff₀ moved, div_lt_iff₀ two]
  constructor <;> intro h <;> nlinarith

/-! ## The model -/

variable {Ω : Type*} [MeasurableSpace Ω]

/-- Equation (1) of the paper, with room for a relation that changes. The path of the predictor is given;
only the surprises are random. They have mean zero, one variance, and no correlation between years. -/
structure Model (P : Measure Ω) where
  constant : ℝ
  slope : ℝ
  /-- Value of the predictor that was known before year `t`. -/
  predictor : ℕ → ℝ
  /-- How far the relation has moved in year `t`; zero in every year if it is stable. -/
  change : ℕ → ℝ
  /-- The part of the premium that nobody can foresee. -/
  surprise : ℕ → Ω → ℝ
  variance : ℝ
  surprise_mem : ∀ t, MemLp (surprise t) 2 P
  surprise_mean : ∀ t, ∫ ω, surprise t ω ∂P = 0
  surprise_variance : ∀ t, ∫ ω, surprise t ω ^ 2 ∂P = variance
  surprise_uncorrelated : ∀ s t, s ≠ t → ∫ ω, surprise s ω * surprise t ω ∂P = 0

variable {P : Measure Ω} (M : Model P)

namespace Model

/-- The equity premium of year `t`. -/
def premium (ω : Ω) (t : ℕ) : ℝ := M.constant + M.slope * M.predictor t + M.change t + M.surprise t ω

/-- Distance of the predictor from its past average when the forecast for year `T` is made. -/
noncomputable def signal (T : ℕ) : ℝ := M.predictor T - average T M.predictor

/-- Expected squared error of the average minus that of the line, for year `T`: positive when the
predictor helps. The paper estimates its average over the years. -/
noncomputable def expectedGain (T : ℕ) : ℝ :=
  ∫ ω, (M.premium ω T - average T (M.premium ω)) ^ 2 ∂P
    - ∫ ω, (M.premium ω T - line T M.predictor (M.premium ω) (M.predictor T)) ^ 2 ∂P

theorem variance_nonneg : 0 ≤ M.variance := by
  rw [← M.surprise_variance 0]
  exact integral_nonneg fun ω => sq_nonneg _

end Model

/-- The past average is the line at the average predictor plus the average surprise. -/
theorem average_premium {T : ℕ} (moved : 0 < spread T M.predictor) (stable : ∀ t < T, M.change t = 0) (ω : Ω) :
    average T (M.premium ω) = M.constant + M.slope * average T M.predictor + (∑ t ∈ range T, M.surprise t ω) / T := by
  have years := years_ne_zero moved
  have same : ∑ t ∈ range T, M.premium ω t
      = T * M.constant + M.slope * ∑ t ∈ range T, M.predictor t + ∑ t ∈ range T, M.surprise t ω := by
    rw [sum_congr rfl fun t ht => show M.premium ω t = M.constant + M.slope * M.predictor t + M.surprise t ω by
      rw [Model.premium, stable t (mem_range.mp ht), add_zero]]
    simp only [sum_add_distrib, sum_const, card_range, nsmul_eq_mul, mul_sum]
  simp only [average, same]
  field_simp

/-- The fitted slope is the true one plus an error made of past surprises. -/
theorem fittedSlope_premium {T : ℕ} (moved : 0 < spread T M.predictor) (stable : ∀ t < T, M.change t = 0) (ω : Ω) :
    fittedSlope T M.predictor (M.premium ω) = M.slope
      + ∑ t ∈ range T, (M.predictor t - average T M.predictor) / spread T M.predictor * M.surprise t ω := by
  have own : ∑ t ∈ range T, (M.predictor t - average T M.predictor) * M.predictor t = spread T M.predictor := by
    have (t : ℕ) : (M.predictor t - average T M.predictor) * M.predictor t = (M.predictor t - average T M.predictor) ^ 2
        + average T M.predictor * (M.predictor t - average T M.predictor) := by ring
    simp only [this, sum_add_distrib, ← mul_sum, sum_distances, spread, mul_zero, add_zero]
  have same : ∑ t ∈ range T, (M.predictor t - average T M.predictor) * M.premium ω t
      = M.slope * spread T M.predictor + ∑ t ∈ range T, (M.predictor t - average T M.predictor) * M.surprise t ω := by
    rw [sum_congr rfl fun t ht => show (M.predictor t - average T M.predictor) * M.premium ω t
        = M.constant * (M.predictor t - average T M.predictor)
          + M.slope * ((M.predictor t - average T M.predictor) * M.predictor t)
          + (M.predictor t - average T M.predictor) * M.surprise t ω by
      rw [Model.premium, stable t (mem_range.mp ht)]; ring]
    simp only [sum_add_distrib, ← mul_sum, sum_distances, own, mul_zero, zero_add]
  rw [fittedSlope, same, add_div, mul_div_assoc, div_self moved.ne', mul_one, sum_div]
  congr 1
  exact sum_congr rfl fun t _ => by ring

variable [IsProbabilityMeasure P]

/-- Expected square of a number plus a weighted sum of surprises. -/
theorem integral_square (k : ℝ) (z : ℕ → ℝ) (n : ℕ) :
    ∫ ω, (k + ∑ t ∈ range n, z t * M.surprise t ω) ^ 2 ∂P = k ^ 2 + M.variance * ∑ t ∈ range n, z t ^ 2 := by
  have single (t : ℕ) : Integrable (fun ω => z t * M.surprise t ω) P :=
    ((M.surprise_mem t).integrable one_le_two).const_mul _
  have pair (s t : ℕ) : Integrable (fun ω => (z s * M.surprise s ω) * (z t * M.surprise t ω)) P :=
    ((M.surprise_mem s).const_mul _).integrable_mul ((M.surprise_mem t).const_mul _)
  have product (s t : ℕ) : ∫ ω, (z s * M.surprise s ω) * (z t * M.surprise t ω) ∂P
      = if s = t then M.variance * z t ^ 2 else 0 := by
    have : (fun ω => (z s * M.surprise s ω) * (z t * M.surprise t ω))
        = fun ω => (z s * z t) * (M.surprise s ω * M.surprise t ω) := by funext ω; ring
    rw [this, integral_const_mul]
    split_ifs with h
    · subst h
      simp only [← sq, M.surprise_variance]
      ring
    · rw [M.surprise_uncorrelated s t h, mul_zero]
  have expand : (fun ω => (k + ∑ t ∈ range n, z t * M.surprise t ω) ^ 2) = fun ω =>
      k ^ 2 + 2 * k * ∑ t ∈ range n, z t * M.surprise t ω
        + ∑ s ∈ range n, ∑ t ∈ range n, (z s * M.surprise s ω) * (z t * M.surprise t ω) := by
    funext ω
    rw [← sum_mul_sum]
    ring
  have sums : Integrable (fun ω => ∑ t ∈ range n, z t * M.surprise t ω) P :=
    integrable_finsetSum _ fun t _ => single t
  have linear : Integrable (fun ω => k ^ 2 + 2 * k * ∑ t ∈ range n, z t * M.surprise t ω) P :=
    (integrable_const _).add (sums.const_mul _)
  have row (s : ℕ) : Integrable (fun ω => ∑ t ∈ range n, (z s * M.surprise s ω) * (z t * M.surprise t ω)) P :=
    integrable_finsetSum _ fun t _ => pair s t
  have square : Integrable (fun ω => ∑ s ∈ range n, ∑ t ∈ range n,
      (z s * M.surprise s ω) * (z t * M.surprise t ω)) P := integrable_finsetSum _ fun s _ => row s
  rw [expand, integral_add linear square, integral_add (integrable_const _) (sums.const_mul _), integral_const_mul,
    integral_finsetSum _ fun t _ => single t, integral_finsetSum _ fun s _ => row s]
  simp only [integral_finsetSum _ fun t _ => pair _ t, product, integral_const_mul, M.surprise_mean, mul_zero,
    sum_const_zero, integral_const, probReal_univ, one_smul, add_zero, sum_ite_eq, mem_range, mul_sum]
  congr 1
  exact sum_congr rfl fun t ht => ite_eq_left (mem_range.mp ht)

/-! ## The results -/

/-- **What a predictor is worth.** If the relation was stable before year `T`, the expected gain of the line is the squared signal times a difference:
the squared slope less the sampling variance of the fitted slope, `variance / spread`. The last term is the effect of a change in year `T` itself. The
formula is exact, with no large sample. -/
theorem expected_gain {T : ℕ} (moved : 0 < spread T M.predictor) (stable : ∀ t < T, M.change t = 0) :
    M.expectedGain T = M.signal T ^ 2 * (M.slope ^ 2 - M.variance / spread T M.predictor)
      + 2 * M.slope * M.signal T * M.change T := by
  have years := years_ne_zero moved
  set S := spread T M.predictor with hS
  set d := M.signal T with hd
  let v (t : ℕ) : ℝ := if t = T then 1 else -1 / T
  let w (t : ℕ) : ℝ := if t = T then 0 else (M.predictor t - average T M.predictor) / S
  have below {t : ℕ} (ht : t ∈ range T) : t ≠ T := (mem_range.mp ht).ne
  have of_average (ω : Ω) : M.premium ω T - average T (M.premium ω)
      = (M.slope * d + M.change T) + ∑ t ∈ range (T + 1), v t * M.surprise t ω := by
    rw [sum_range_succ, sum_congr rfl fun t ht => show v t * M.surprise t ω = -1 / T * M.surprise t ω by
      simp [v, below ht], ← mul_sum, average_premium M moved stable, Model.premium]
    simp only [v, ite_true, hd, Model.signal]
    field_simp
    ring
  have of_line (ω : Ω) : M.premium ω T - line T M.predictor (M.premium ω) (M.predictor T)
      = M.change T + ∑ t ∈ range (T + 1), (v t - d * w t) * M.surprise t ω := by
    have split : ∑ t ∈ range (T + 1), (v t - d * w t) * M.surprise t ω
        = ∑ t ∈ range (T + 1), v t * M.surprise t ω
          - d * ∑ t ∈ range T, (M.predictor t - average T M.predictor) / S * M.surprise t ω := by
      simp only [sub_mul, sum_sub_distrib, mul_assoc, ← mul_sum]
      congr 2
      rw [sum_range_succ, sum_congr rfl fun t ht => show w t * M.surprise t ω
        = (M.predictor t - average T M.predictor) / S * M.surprise t ω by simp [w, below ht]]
      simp [w]
    rw [line, ← sub_sub, of_average, split, fittedSlope_premium M moved stable, ← Model.signal, ← hd, ← hS]
    ring
  have weights : ∑ t ∈ range (T + 1), v t ^ 2 - ∑ t ∈ range (T + 1), (v t - d * w t) ^ 2 = -(d ^ 2 / S) := by
    rw [← sum_sub_distrib, sum_range_succ,
      sum_congr rfl fun t ht => show v t ^ 2 - (v t - d * w t) ^ 2
        = -(2 * d / (T * S)) * (M.predictor t - average T M.predictor)
          - d ^ 2 / S ^ 2 * (M.predictor t - average T M.predictor) ^ 2 by
        simp only [v, w, below ht, ite_false]; field_simp; ring]
    rw [sum_sub_distrib, ← mul_sum, ← mul_sum, sum_distances, ← spread, ← hS]
    simp only [v, w, ite_true]
    field_simp
    ring
  rw [Model.expectedGain]
  simp only [of_average, of_line, integral_square]
  linear_combination M.variance * weights

/-- With a stable relation the line beats the average exactly when the true slope is larger than the standard error of
its estimate, `variance / spread` being the square of that error. A real relation is not enough (footnote 3). -/
theorem line_wins_iff {T : ℕ} (moved : 0 < spread T M.predictor) (stable : ∀ t ≤ T, M.change t = 0)
    (signal : M.signal T ≠ 0) : 0 < M.expectedGain T ↔ M.variance / spread T M.predictor < M.slope ^ 2 := by
  rw [expected_gain M moved fun t ht => stable t ht.le, stable T le_rfl, mul_zero, add_zero,
    mul_pos_iff_of_pos_left (sq_pos_of_ne_zero signal), sub_pos]

/-- **The paper's diagnosis** (page 1464). Suppose the line is expected to beat the average in year `S` and to lose to
it in a later year `T`. Then the relation has changed by then: with a stable relation more years never turn an
expected gain into an expected loss, so a lack of data shows up as bad forecasts early, never as bad forecasts late. -/
theorem late_failure_means_change {S T : ℕ} (later : S ≤ T) (moved : 0 < spread S M.predictor)
    (good_early : 0 < M.expectedGain S) (bad_late : M.expectedGain T < 0) : ∃ t ≤ T, M.change t ≠ 0 := by
  by_contra never
  push Not at never
  have moved' := moved.trans_le (spread_mono later M.predictor)
  rw [expected_gain M moved fun t ht => never t (ht.le.trans later), never S later, mul_zero, add_zero] at good_early
  rw [expected_gain M moved' fun t ht => never t ht.le, never T le_rfl, mul_zero, add_zero] at bad_late
  have early := pos_of_mul_pos_right good_early (sq_nonneg _)
  have smaller := div_le_div_of_nonneg_left M.variance_nonneg moved (spread_mono later M.predictor)
  exact absurd bad_late (not_lt.mpr (mul_nonneg (sq_nonneg _) (by linarith)))

/-- A relation that has kept half of its slope or less makes the line lose, however many years it was fitted to.
In year `T` the slope is `now` instead of the one that ruled before; the line still turns around the old centre. -/
theorem half_the_slope_is_not_enough {T : ℕ} (moved : 0 < spread T M.predictor) (stable : ∀ t < T, M.change t = 0)
    (now : ℝ) (turned : M.change T = (now - M.slope) * M.signal T) (weaker : M.slope * now ≤ M.slope ^ 2 / 2) :
    M.expectedGain T ≤ 0 := by
  rw [expected_gain M moved stable, turned]
  have noise := div_nonneg M.variance_nonneg moved.le
  have : M.signal T ^ 2 * (M.slope ^ 2 - M.variance / spread T M.predictor)
      + 2 * M.slope * M.signal T * ((now - M.slope) * M.signal T)
      = -(M.signal T ^ 2 * (M.slope ^ 2 - 2 * (M.slope * now) + M.variance / spread T M.predictor)) := by ring
  rw [this, neg_nonpos]
  exact mul_nonneg (sq_nonneg _) (by linarith)

/-- Expected in-sample evidence: the true one plus the variance of one surprise, which is there for any predictor. -/
theorem expected_fitGain {T : ℕ} (moved : 0 < spread T M.predictor) (stable : ∀ t < T, M.change t = 0) :
    ∫ ω, fitGain T M.predictor (M.premium ω) ∂P = M.slope ^ 2 * spread T M.predictor + M.variance := by
  have weights : ∑ t ∈ range T, ((M.predictor t - average T M.predictor) / spread T M.predictor) ^ 2
      = 1 / spread T M.predictor := by
    simp only [div_pow]
    rw [← sum_div, ← spread]
    have := moved.ne'
    field_simp
  simp only [fitGain_eq moved, fittedSlope_premium M moved stable]
  rw [integral_mul_const, integral_square, weights]
  have := moved.ne'
  field_simp

/-- **Why the fit convinces and the forecast fails.** A predictor without any information is expected to improve
the fit of the years behind it, and to worsen the forecast of the year ahead whenever it gives a signal. -/
theorem noise_fits_but_does_not_forecast {T : ℕ} (moved : 0 < spread T M.predictor) (stable : ∀ t ≤ T, M.change t = 0)
    (useless : M.slope = 0) (random : 0 < M.variance) (signal : M.signal T ≠ 0) :
    0 < ∫ ω, fitGain T M.predictor (M.premium ω) ∂P ∧ M.expectedGain T < 0 := by
  constructor
  · rw [expected_fitGain M moved fun t ht => stable t ht.le, useless]
    linarith
  · rw [expected_gain M moved fun t ht => stable t ht.le, useless, stable T le_rfl]
    have := mul_pos (sq_pos_of_ne_zero signal) (div_pos random moved)
    nlinarith

/-- The assumptions can hold together, for every line, every path of the predictor and every pattern of changes:
let the surprises be independent draws from a normal distribution. -/
theorem assumptions_are_possible (constant slope : ℝ) (predictor change : ℕ → ℝ) :
    ∃ (World : Type) (_ : MeasurableSpace World) (P : Measure World) (_ : IsProbabilityMeasure P) (M : Model P),
      M.constant = constant ∧ M.slope = slope ∧ M.predictor = predictor ∧ M.change = change ∧ M.variance = 1 := by
  obtain ⟨World, _, P, draw, measurable, law, independent, _⟩ := exists_iid ℕ (gaussianReal 0 1)
  have mem (t : ℕ) : MemLp (draw t) 2 P := (law t).memLp (memLp_id_gaussianReal' 2 (by simp))
  have mean (t : ℕ) : ∫ ω, draw t ω ∂P = 0 := by rw [(law t).integral_eq, integral_id_gaussianReal]
  refine ⟨World, _, P, inferInstance,
    ⟨constant, slope, predictor, change, draw, 1, mem, mean, fun t => ?_, fun s t h => ?_⟩, rfl, rfl, rfl, rfl, rfl⟩
  · have := (law t).variance_eq
    rw [variance_of_integral_eq_zero (measurable t).aemeasurable (mean t), variance_id_gaussianReal] at this
    simpa using this
  · rw [IndepFun.integral_fun_mul_eq_mul_integral (independent.indepFun h) (measurable s).aestronglyMeasurable
      (measurable t).aestronglyMeasurable, mean, mean, mul_zero]

end EquityPremium
