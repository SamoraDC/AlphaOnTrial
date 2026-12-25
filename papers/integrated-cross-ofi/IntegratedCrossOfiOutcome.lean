module

public import Common
public import IntegratedCrossOfi

/-!
# Cont, Cucuringu and Zhang (2023) after the opening: what a forecast without information scores, and what a taker must know

* `knowing_nothing_costs`: forecast each of `n + 1` minutes from the other `n` by least squares with `q` slopes. If nothing can be forecast, the R² is
  on average at most `-q / (n + 1 - q)`, whatever the predictors are. With 30 minutes, seven spans and a constant that is -8/23, about -35%.
* `minutes_worth_trading`: market orders can pay only if the share of minutes with a position is below the average square of what is known of the
  move, divided by the square of what a minute with a position costs.

Then we check on which side of the two conditions the numbers printed in the paper and those measured in eight crypto futures lie.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Matrix Finset IntegratedCrossOfi

namespace IntegratedCrossOfiOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-! ## The next minute: the price of knowing nothing -/

/-- The rows of a run of `n + 1` minutes without minute `i`. -/
def without {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (i : Fin (n + 1)) : Matrix (Fin n) (Fin q) ℝ := X.submatrix i.succAbove id

/-- How far the predictors of minute `i` lie from those of the other minutes, in the measure of least squares. -/
noncomputable def distance {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (i : Fin (n + 1)) : ℝ :=
  X i ⬝ᵥ (((without X i)ᵀ * without X i)⁻¹ *ᵥ X i)

/-- Leaving out a row takes the products of its entries out of the table of products. -/
theorem products_without {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (i : Fin (n + 1)) :
    Xᵀ * X = (without X i)ᵀ * without X i + vecMulVec (X i) (X i) := by
  ext a b
  rw [Matrix.add_apply, Matrix.mul_apply, Matrix.mul_apply, vecMulVec_apply, Fin.sum_univ_succAbove _ i, add_comm]
  rfl

theorem distance_nonneg {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (i : Fin (n + 1)) (solvable : IsUnit ((without X i)ᵀ * without X i).det) :
    0 ≤ distance X i := by
  set W := without X i
  set u := (Wᵀ * W)⁻¹ *ᵥ X i with hu
  have back : (Wᵀ * W) *ᵥ u = X i := by rw [hu, mulVec_mulVec, mul_nonsing_inv _ solvable, one_mulVec]
  have : distance X i = (W *ᵥ u) ⬝ᵥ (W *ᵥ u) := by
    change X i ⬝ᵥ u = _
    conv_lhs => rw [← back]
    rw [← mulVec_mulVec, dotProduct_comm, dotProduct_mulVec, vecMul_transpose]
  rw [this]
  exact Finset.sum_nonneg fun s _ => mul_self_nonneg _

/-- The distance `d` of a minute from the others gives its weight in the whole run, `d / (1 + d)`. -/
theorem weight_of_distance {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (whole : IsUnit (Xᵀ * X).det) (i : Fin (n + 1))
    (solvable : IsUnit ((without X i)ᵀ * without X i).det) :
    X i ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ X i) = distance X i / (1 + distance X i) := by
  have positive : 0 < 1 + distance X i := by linarith [distance_nonneg X i solvable]
  set u := ((without X i)ᵀ * without X i)⁻¹ *ᵥ X i with hu
  have forward : (Xᵀ * X) *ᵥ u = (1 + distance X i) • X i := by
    have square : vecMulVec (X i) (X i) *ᵥ u = distance X i • X i := by
      ext a
      change ∑ b, X i a * X i b * u b = (∑ b, X i b * u b) * X i a
      rw [Finset.sum_mul]
      exact Finset.sum_congr rfl fun b _ => by ring
    rw [products_without X i, add_mulVec, square, hu, mulVec_mulVec, mul_nonsing_inv _ solvable, one_mulVec, add_smul, one_smul]
  have back : (1 + distance X i) • ((Xᵀ * X)⁻¹ *ᵥ X i) = u := by
    rw [← mulVec_smul, ← forward, mulVec_mulVec, nonsing_inv_mul _ whole, one_mulVec]
  have : (1 + distance X i) * (X i ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ X i)) = distance X i := by
    rw [← smul_eq_mul, ← dotProduct_smul, back]; rfl
  rw [eq_div_iff positive.ne', mul_comm]
  exact this

/-- The weights of all minutes add up to the number of slopes. -/
theorem weights_add_up {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (whole : IsUnit (Xᵀ * X).det) :
    ∑ i, X i ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ X i) = q := by
  have : ∑ i, X i ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ X i) = trace (X * ((Xᵀ * X)⁻¹ * Xᵀ)) := by
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Matrix.diag_apply, Matrix.mul_apply]
    exact Finset.sum_congr rfl fun a _ => by rw [Matrix.mul_apply]; rfl
  rw [this, trace_mul_comm, Matrix.mul_assoc, nonsing_inv_mul _ whole, trace_one, Fintype.card_fin]

/-- The average distance is at least `q / (n + 1 - q)`: the bound is reached when all minutes are equally far from the others. -/
theorem average_distance {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (few : q < n + 1) (whole : IsUnit (Xᵀ * X).det)
    (solvable : ∀ i, IsUnit ((without X i)ᵀ * without X i).det) :
    (q : ℝ) / (n + 1 - q) ≤ (∑ i, distance X i) / (n + 1) := by
  have N : (0 : ℝ) < n + 1 := by positivity
  have gap : (0 : ℝ) < n + 1 - q := by have : (q : ℝ) < n + 1 := by exact_mod_cast few
                                       linarith
  set m : ℝ := q / (n + 1 - q) with hm
  have m0 : 0 ≤ m := div_nonneg (Nat.cast_nonneg _) gap.le
  have share : (q : ℝ) = (n + 1) * (m / (1 + m)) := by rw [hm]; field_simp; ring
  -- a curve that bends down lies below its tangent
  have tangent (i : Fin (n + 1)) : distance X i / (1 + distance X i) ≤ m / (1 + m) + (distance X i - m) / (1 + m) ^ 2 := by
    have d0 := distance_nonneg X i (solvable i)
    have : m / (1 + m) + (distance X i - m) / (1 + m) ^ 2 - distance X i / (1 + distance X i)
        = (distance X i - m) ^ 2 / ((1 + m) ^ 2 * (1 + distance X i)) := by
      field_simp; ring
    have : 0 ≤ (distance X i - m) ^ 2 / ((1 + m) ^ 2 * (1 + distance X i)) := by positivity
    linarith
  have total := Finset.sum_le_sum fun i (_ : i ∈ univ) => tangent i
  simp only [← weight_of_distance X whole _ (solvable _), weights_add_up X whole, sum_add_distrib, sum_const, card_univ,
    Fintype.card_fin, nsmul_eq_mul, ← Finset.sum_div, sum_sub_distrib, Nat.cast_add, Nat.cast_one] at total
  rw [share] at total
  have : 0 ≤ (∑ i, distance X i - (n + 1) * m) / (1 + m) ^ 2 := by linarith
  have := (div_nonneg_iff.1 this).resolve_right fun h => absurd h.2 (not_le.2 (by positivity))
  rw [le_div_iff₀ N]
  linarith [this.1]

/-- **The price of knowing nothing.** Take any run of `n + 1` minutes with any predictors `X`, one column of ones for the constant among the `q`
columns. Forecast each minute in turn by least squares on the other `n`. The returns have the same variance and are unrelated to each other, so
nothing can be forecast. Then the out-of-sample R², averaged over the minute that is forecast, is at most `-q / (n + 1 - q)`. No law is assumed for
the predictors or for the returns. `solvable` says that no minute is needed to tell the predictors apart. -/
theorem knowing_nothing_costs {n q : ℕ} (X : Matrix (Fin (n + 1)) (Fin q) ℝ) (few : q < n + 1) (whole : IsUnit (Xᵀ * X).det)
    (solvable : ∀ i, IsUnit ((without X i)ᵀ * without X i).det) {y : Fin (n + 1) → Ω → ℝ} {v : ℝ} (hy : ∀ s, MemLp (y s) 2 P)
    (positive : 0 < v) (size : ∀ s, ∫ ω, y s ω * y s ω ∂P = v) (unrelated : ∀ s t, s ≠ t → ∫ ω, y s ω * y t ω ∂P = 0) :
    (∑ i, outOfSampleR2 P (y i) fun ω => leastSquares (without X i) (X i) fun s => y (i.succAbove s) ω) / (n + 1)
      ≤ -(q / (n + 1 - q) : ℝ) := by
  have each (i : Fin (n + 1)) :
      outOfSampleR2 P (y i) (fun ω => leastSquares (without X i) (X i) fun s => y (i.succAbove s) ω) = -distance X i :=
    least_squares_on_noise (without X i) (X i) (solvable i) (fun s => hy _) (hy i) positive (by simpa only [sq] using size i)
      (fun s => size _) (fun s t other => unrelated _ _ fun h => other (Fin.succAbove_right_injective h))
      fun s => unrelated _ _ (Fin.succAbove_ne i s).symm
  simp only [each, Finset.sum_neg_distrib, neg_div]
  exact neg_le_neg (average_distance X few whole solvable)

/-- The same for the forecast that a trader makes, that of the last minute. The predictors are random now, and any minute of the run could as well have
been the last. Then the expected distance of the last minute, which is what least squares loses on it, is at least `q / (n + 1 - q)`. -/
theorem the_last_minute [IsProbabilityMeasure P] {n q : ℕ} {X : Ω → Matrix (Fin (n + 1)) (Fin q) ℝ} (few : q < n + 1)
    (whole : ∀ ω, IsUnit ((X ω)ᵀ * X ω).det) (solvable : ∀ ω i, IsUnit ((without (X ω) i)ᵀ * without (X ω) i).det)
    (finite : ∀ i, Integrable (fun ω => distance (X ω) i) P)
    (alike : ∀ i, ∫ ω, distance (X ω) i ∂P = ∫ ω, distance (X ω) (Fin.last n) ∂P) :
    (q : ℝ) / (n + 1 - q) ≤ ∫ ω, distance (X ω) (Fin.last n) ∂P := by
  have average : ∫ ω, (∑ i, distance (X ω) i) / ((n : ℝ) + 1) ∂P = ∫ ω, distance (X ω) (Fin.last n) ∂P := by
    rw [integral_div, integral_finsetSum _ fun i _ => finite i]
    simp only [alike, sum_const, card_univ, Fintype.card_fin, nsmul_eq_mul, Nat.cast_add, Nat.cast_one]
    field_simp
  rw [← average]
  calc (q : ℝ) / (n + 1 - q) = ∫ _, (q : ℝ) / (n + 1 - q) ∂P := by simp
    _ ≤ _ := integral_mono (integrable_const _) ((integrable_finsetSum _ fun i _ => finite i).div_const _)
        fun ω => average_distance (X ω) few (whole ω) (solvable ω)

/-! The numbers, in percent. The paper regresses on 30 minutes with seven spans and a constant (p. 1384). -/

-- measured: comparison[R² out of sample % = Next minute: own flow, least squares][Paper]
def printedOwn : ℚ := -37.0
-- measured: comparison[R² out of sample % = … all contracts, LASSO][Paper]
def printedAll : ℚ := -10.0
-- measured: noise[Flow = added up over the last 1 to 30 minutes; Assets = 100][Own flow, least squares %]
def noiseOwnSpans : ℚ := -50.0891
-- measured: noise[Flow = added up over the last 1 to 30 minutes; Assets = 100][All assets, LASSO %]
def noiseAllSpans : ℚ := -14.2386
-- measured: noise[Flow = of the single minute 1 to 30 minutes ago; Assets = 100][Own flow, least squares %]
def noiseOwnSingle : ℚ := -38.6923
-- measured: noise[Flow = of the single minute 1 to 30 minutes ago; Assets = 100][All assets, LASSO %]
def noiseAllSingle : ℚ := -11.0094
-- measured: others_same_method.after_sample.estimate
def sameMethod : ℚ := -4.05269

/-- The published score of the model with the own flow is not above the limit for useless predictors. The published gain of 27 points is smaller than
the gain that random numbers show, whichever way the spans of the predictors are read. With one estimator for both models the measured gain is below
zero. -/
theorem the_printed_gain_needs_no_information :
    printedOwn / 100 ≤ -((8 : ℚ) / (30 + 1 - 8)) ∧ printedAll - printedOwn < noiseAllSpans - noiseOwnSpans ∧
      printedAll - printedOwn < noiseAllSingle - noiseOwnSingle ∧ sameMethod < 0 := by
  norm_num [printedOwn, printedAll, noiseOwnSpans, noiseAllSpans, noiseOwnSingle, noiseAllSingle, sameMethod]

/-! ## Money: in how many minutes may a taker trade? -/

/-- **How often a taker may trade.** `position` is 1, -1 or 0, so its average square is the share of minutes with a position. If market orders that
cost `cost` a minute earn anything, that share is below the average square of the known part of the move divided by the squared cost. -/
theorem minutes_worth_trading {position known surprise : Ω → ℝ} {cost : ℝ} (hp : MemLp position 2 P) (hk : MemLp known 2 P)
    (hs : MemLp surprise 2 P) (unknown : ∫ ω, position ω * surprise ω ∂P = 0) (costly : 0 < cost)
    (trades : 0 < ∫ ω, position ω ^ 2 ∂P) (pays : 0 < profit P position (fun ω => known ω + surprise ω) cost) :
    ∫ ω, position ω ^ 2 ∂P < (∫ ω, known ω ^ 2 ∂P) / cost ^ 2 := by
  rw [lt_div_iff₀ (by positivity), mul_comm]
  exact trading_needs_skill hp hk hs unknown costly.le trades pays

-- measured: needed[Days = Later][Known from all contracts, bp]
def known : ℚ := 0.307118
-- measured: needed[Days = Later][Minutes with a position %]
def tradedPercent : ℚ := 10.7869
-- measured: needed[Days = Later][Cost of a minute with a position, bp]
def averageCost : ℚ := 14.2

/-- With what the forecasts know and the average cost, fewer than one minute in a thousand is worth a trade, and the rule held a position in more than
one in ten. That would be too many minutes even at a cost of one basis point a minute. -/
theorem the_rule_trades_too_often :
    known ^ 2 / averageCost ^ 2 < 1 / 1000 ∧ 1 / 10 < tradedPercent / 100 ∧ known ^ 2 / 1 ^ 2 < tradedPercent / 100 := by
  norm_num [known, tradedPercent, averageCost]

/-! ## The hypotheses can hold together -/

/-- Three minutes with a constant as the only predictor. -/
def constant : Matrix (Fin 3) (Fin 1) ℝ := Matrix.of fun _ _ => 1

/-- Each of them can be left out. -/
example : IsUnit (constantᵀ * constant).det ∧ ∀ i, IsUnit ((without constant i)ᵀ * without constant i).det := by
  refine ⟨?_, fun i => ?_⟩ <;> norm_num [constant, without, Matrix.mul_apply, det_fin_one]

/-- Returns of equal size that are unrelated: `y s` is one in state `s` and zero in the others. -/
example (n : ℕ) : (∀ s : Fin (n + 1), ∫ ω, (if ω = s then (1 : ℝ) else 0) * (if ω = s then 1 else 0) ∂Measure.count = 1) ∧
    ∀ s t : Fin (n + 1), s ≠ t → ∫ ω, (if ω = s then (1 : ℝ) else 0) * (if ω = t then 1 else 0) ∂Measure.count = 0 := by
  refine ⟨fun s => ?_, fun s t other => ?_⟩
  · simp [integral_count]
  · simp [integral_count, other.symm]

/-- A taker who knows a move of two and pays one earns something, so the last condition can be met. -/
example : 0 < profit (Measure.dirac ()) (fun _ => 1) (fun _ => 2 + 0) 1 := by norm_num [profit]

end IntegratedCrossOfiOutcome
