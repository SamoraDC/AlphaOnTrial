module

public import Common
public import Mathlib.MeasureTheory.Function.L2Space
public import Mathlib.Probability.Independence.Integration
public import Mathlib.LinearAlgebra.Matrix.NonsingularInverse

/-!
# Cont, Cucuringu and Zhang (2023): when does the flow of other assets help?

Three questions of the paper, each with the condition that answers it.

* Next minute: a forecast that knows nothing has an R² below zero, by its mean square over that of the return. So an estimator that gives small
  forecasts beats one that gives large forecasts, although neither has any information.
* Same minute: other assets seem to move a price as long as the flow of the asset itself is measured with an error. Without the error this effect is
  gone.
* Money: market orders can pay only if the part of the price move that can be known is large enough for their cost.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Matrix

namespace IntegratedCrossOfi

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-! ## The next minute -/

/-- Out-of-sample R² of the forecast `f` of the return `y`, against a forecast of zero. -/
noncomputable def outOfSampleR2 (P : Measure Ω) (y f : Ω → ℝ) : ℝ := 1 - (∫ ω, (y ω - f ω) ^ 2 ∂P) / ∫ ω, y ω ^ 2 ∂P

/-- A forecast gains twice its product with the return and loses its own size. -/
theorem r2_of_forecast {y f : Ω → ℝ} (hy : MemLp y 2 P) (hf : MemLp f 2 P) (moves : 0 < ∫ ω, y ω ^ 2 ∂P) :
    outOfSampleR2 P y f = (2 * ∫ ω, y ω * f ω ∂P - ∫ ω, f ω ^ 2 ∂P) / ∫ ω, y ω ^ 2 ∂P := by
  have yf : Integrable (fun ω => y ω * f ω) P := hy.integrable_mul hf
  have expand : (fun ω => (y ω - f ω) ^ 2) = fun ω => y ω ^ 2 - 2 * (y ω * f ω) + f ω ^ 2 := by
    funext ω; ring
  have yy := hy.integrable_sq
  have ff := hf.integrable_sq
  rw [outOfSampleR2, expand, integral_add (by fun_prop) ff, integral_sub yy (yf.const_mul 2), integral_const_mul]
  field_simp
  ring

/-- **A gain without information.** `f` and `g` are two forecasts made before the return `y`, for example by LASSO on the flow of
all assets and by least squares on the own flow. The return is independent of both and zero on average: nothing can be known
about it. Still the R² of `f` is higher whenever `f` is the smaller forecast, by exactly the difference
between their mean squares, as a share of the mean square of the return. -/
theorem gain_without_information [IsProbabilityMeasure P] {y f g : Ω → ℝ} (hy : MemLp y 2 P) (hf : MemLp f 2 P) (hg : MemLp g 2 P)
    (nothing_f : IndepFun y f P) (nothing_g : IndepFun y g P) (centred : ∫ ω, y ω ∂P = 0) (moves : 0 < ∫ ω, y ω ^ 2 ∂P) :
    outOfSampleR2 P y f - outOfSampleR2 P y g = ((∫ ω, g ω ^ 2 ∂P) - ∫ ω, f ω ^ 2 ∂P) / ∫ ω, y ω ^ 2 ∂P := by
  have zero {h : Ω → ℝ} (hh : MemLp h 2 P) (ind : IndepFun y h P) : ∫ ω, y ω * h ω ∂P = 0 := by
    rw [ind.integral_fun_mul_eq_mul_integral hy.aestronglyMeasurable hh.aestronglyMeasurable, centred, zero_mul]
  rw [r2_of_forecast hy hf moves, r2_of_forecast hy hg moves, zero hf nothing_f, zero hg nothing_g]
  ring

/-- Least squares in a window of `n` minutes: the returns `z`, the predictors `X`, one row per minute, and the predictors `new` of the
minute to forecast. -/
noncomputable def leastSquares {n p : ℕ} (X : Matrix (Fin n) (Fin p) ℝ) (new : Fin p → ℝ) (z : Fin n → ℝ) : ℝ :=
  new ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ (Xᵀ *ᵥ z))

/-- How bad least squares is when there is nothing to find. All returns have variance `v` and no relation with each other. Then the R² is minus the
distance of the new predictors from the origin, measured by the predictors of the window. Many predictors and few minutes make this distance large,
whatever the predictors are. -/
theorem least_squares_on_noise {n p : ℕ} (X : Matrix (Fin n) (Fin p) ℝ) (new : Fin p → ℝ) (solvable : IsUnit (Xᵀ * X).det)
    {z : Fin n → Ω → ℝ} {y : Ω → ℝ} {v : ℝ} (hz : ∀ s, MemLp (z s) 2 P) (hy : MemLp y 2 P) (positive : 0 < v)
    (size_y : ∫ ω, y ω ^ 2 ∂P = v) (size_z : ∀ s, ∫ ω, z s ω * z s ω ∂P = v)
    (past : ∀ s t, s ≠ t → ∫ ω, z s ω * z t ω ∂P = 0) (future : ∀ s, ∫ ω, y ω * z s ω ∂P = 0) :
    outOfSampleR2 P y (fun ω => leastSquares X new fun s => z s ω) = -(new ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ new)) := by
  set a : Fin n → ℝ := X *ᵥ ((Xᵀ * X)⁻¹ *ᵥ new) with ha
  have symmetric : ((Xᵀ * X)⁻¹)ᵀ = (Xᵀ * X)⁻¹ := by
    rw [transpose_nonsing_inv, transpose_mul, transpose_transpose]
  have linear (w : Fin n → ℝ) : leastSquares X new w = ∑ s, a s * w s := by
    change new ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ (Xᵀ *ᵥ w)) = a ⬝ᵥ w
    rw [ha, dotProduct_mulVec, dotProduct_mulVec, vecMul_transpose, ← mulVec_transpose, symmetric]
  have weights : ∑ s, a s * a s = new ⬝ᵥ ((Xᵀ * X)⁻¹ *ᵥ new) := by
    change a ⬝ᵥ a = _
    conv_lhs => rw [ha, dotProduct_mulVec, ← mulVec_transpose, mulVec_mulVec, mulVec_mulVec, mul_nonsing_inv _ solvable, one_mulVec]
  have hf : MemLp (fun ω => ∑ s, a s * z s ω) 2 P := memLp_finsetSum _ fun s _ => (hz s).const_mul (a s)
  have cross : ∫ ω, y ω * ∑ s, a s * z s ω ∂P = 0 := by
    have : (fun ω => y ω * ∑ s, a s * z s ω) = fun ω => ∑ s, a s * (y ω * z s ω) := by
      funext ω; rw [Finset.mul_sum]; exact Finset.sum_congr rfl fun s _ => by ring
    have yz (s : Fin n) : Integrable (fun ω => a s * (y ω * z s ω)) P := (hy.integrable_mul (hz s)).const_mul (a s)
    rw [this, integral_finsetSum _ fun s _ => yz s]
    simp [integral_const_mul, future]
  have square : ∫ ω, (∑ s, a s * z s ω) ^ 2 ∂P = v * ∑ s, a s * a s := by
    have : (fun ω => (∑ s, a s * z s ω) ^ 2) = fun ω => ∑ s, ∑ t, (a s * a t) * (z s ω * z t ω) := by
      funext ω; rw [sq, Finset.sum_mul_sum]
      exact Finset.sum_congr rfl fun s _ => Finset.sum_congr rfl fun t _ => by ring
    have int (s t : Fin n) : Integrable (fun ω => (a s * a t) * (z s ω * z t ω)) P := ((hz s).integrable_mul (hz t)).const_mul _
    rw [this, integral_finsetSum _ fun s _ => integrable_finsetSum _ fun t _ => int s t, Finset.mul_sum]
    refine Finset.sum_congr rfl fun s _ => ?_
    rw [integral_finsetSum _ fun t _ => int s t, Finset.sum_eq_single s]
    · rw [integral_const_mul, size_z]; ring
    · intro t _ other; rw [integral_const_mul, past s t other.symm, mul_zero]
    · simp
  simp only [linear]
  rw [r2_of_forecast hy hf (by rw [size_y]; exact positive), cross, square, size_y, weights]
  field_simp
  ring

/-! ## The same minute -/

/-- A price moves only with the flow of its own book. `flow` is the whole flow of asset i, `seen` what its best level shows of it, `other` the flow of
asset j. All have mean zero, so that products are covariances. The error of the measurement and the rest of the return are unrelated to either flow. -/
structure OwnImpact (P : Measure Ω) where
  flow : Ω → ℝ
  error : Ω → ℝ
  other : Ω → ℝ
  rest : Ω → ℝ
  impact : ℝ
  flow_mem : MemLp flow 2 P
  error_mem : MemLp error 2 P
  other_mem : MemLp other 2 P
  rest_mem : MemLp rest 2 P
  error_flow : ∫ ω, error ω * flow ω ∂P = 0
  error_other : ∫ ω, error ω * other ω ∂P = 0
  rest_flow : ∫ ω, rest ω * flow ω ∂P = 0
  rest_error : ∫ ω, rest ω * error ω ∂P = 0
  rest_other : ∫ ω, rest ω * other ω ∂P = 0

namespace OwnImpact

variable (M : OwnImpact P)

/-- The return of asset i. -/
def ret (ω : Ω) : ℝ := M.impact * M.flow ω + M.rest ω

/-- The flow at the best price. -/
def seen (ω : Ω) : ℝ := M.flow ω + M.error ω

/-- `own` and `cross` are the slopes of the regression of the return on the flow seen in asset i and the flow of asset j: what is left is unrelated to
either. -/
def Regression (own cross : ℝ) : Prop :=
  (∫ ω, (M.ret ω - own * M.seen ω - cross * M.other ω) * M.seen ω ∂P = 0) ∧
    ∫ ω, (M.ret ω - own * M.seen ω - cross * M.other ω) * M.other ω ∂P = 0

end OwnImpact

/-- **Cross-impact as a measurement error.** The slope on the other asset is the impact of the own flow, times how much the two flows
have in common, times the size of the measurement error, over a positive number. The first bracket is the determinant of the
regression, above zero unless the two predictors are the same up to a factor. -/
theorem cross_term_is_measurement_error (M : OwnImpact P) {own cross : ℝ} (fit : M.Regression own cross) :
    cross * (((∫ ω, M.flow ω ^ 2 ∂P) + ∫ ω, M.error ω ^ 2 ∂P) * (∫ ω, M.other ω ^ 2 ∂P) - (∫ ω, M.flow ω * M.other ω ∂P) ^ 2)
      = M.impact * (∫ ω, M.flow ω * M.other ω ∂P) * ∫ ω, M.error ω ^ 2 ∂P := by
  obtain ⟨first, second⟩ := fit
  have ff := M.flow_mem.integrable_sq
  have ee := M.error_mem.integrable_sq
  have oo := M.other_mem.integrable_sq
  have ef : Integrable (fun ω => M.error ω * M.flow ω) P := M.error_mem.integrable_mul M.flow_mem
  have eo : Integrable (fun ω => M.error ω * M.other ω) P := M.error_mem.integrable_mul M.other_mem
  have fo : Integrable (fun ω => M.flow ω * M.other ω) P := M.flow_mem.integrable_mul M.other_mem
  have rf : Integrable (fun ω => M.rest ω * M.flow ω) P := M.rest_mem.integrable_mul M.flow_mem
  have re : Integrable (fun ω => M.rest ω * M.error ω) P := M.rest_mem.integrable_mul M.error_mem
  have ro : Integrable (fun ω => M.rest ω * M.other ω) P := M.rest_mem.integrable_mul M.other_mem
  have one : (fun ω => (M.ret ω - own * M.seen ω - cross * M.other ω) * M.seen ω) = fun ω =>
      (M.impact - own) * M.flow ω ^ 2 + (M.impact - 2 * own) * (M.error ω * M.flow ω) + (-own) * M.error ω ^ 2
        + (-cross) * (M.flow ω * M.other ω) + (-cross) * (M.error ω * M.other ω) + M.rest ω * M.flow ω + M.rest ω * M.error ω := by
    funext ω; simp only [OwnImpact.ret, OwnImpact.seen]; ring
  have two : (fun ω => (M.ret ω - own * M.seen ω - cross * M.other ω) * M.other ω) = fun ω =>
      (M.impact - own) * (M.flow ω * M.other ω) + (-own) * (M.error ω * M.other ω) + (-cross) * M.other ω ^ 2
        + M.rest ω * M.other ω := by
    funext ω; simp only [OwnImpact.ret, OwnImpact.seen]; ring
  rw [one, integral_add (by fun_prop) re, integral_add (by fun_prop) rf, integral_add (by fun_prop) (eo.const_mul _),
    integral_add (by fun_prop) (fo.const_mul _), integral_add (by fun_prop) (ee.const_mul _),
    integral_add (ff.const_mul _) (ef.const_mul _)] at first
  rw [two, integral_add (by fun_prop) ro, integral_add (by fun_prop) (oo.const_mul _),
    integral_add (fo.const_mul _) (eo.const_mul _)] at second
  simp only [integral_const_mul, M.error_flow, M.error_other, M.rest_flow, M.rest_error, M.rest_other] at first second
  linear_combination (∫ ω, M.flow ω * M.other ω ∂P) * first - ((∫ ω, M.flow ω ^ 2 ∂P) + ∫ ω, M.error ω ^ 2 ∂P) * second

/-- The hypotheses hold together. Three states of the world of equal weight: in the first both flows are one, in the second only that of asset j, in
the third only the error of the measurement. The price follows its own flow alone. -/
noncomputable def threeStates : OwnImpact (Measure.count : Measure (Fin 3)) where
  flow := ![1, 0, 0]
  error := ![0, 0, 1]
  other := ![1, 1, 0]
  rest := ![0, 0, 0]
  impact := 1
  flow_mem := MemLp.of_discrete
  error_mem := MemLp.of_discrete
  other_mem := MemLp.of_discrete
  rest_mem := MemLp.of_discrete
  error_flow := by simp [integral_count, Fin.sum_univ_succ]
  error_other := by simp [integral_count, Fin.sum_univ_succ]
  rest_flow := by simp [integral_count, Fin.sum_univ_succ]
  rest_error := by simp [integral_count, Fin.sum_univ_succ]
  rest_other := by simp [integral_count, Fin.sum_univ_succ]

/-- There the regression gives asset j a slope of one third, as much as the asset itself, although asset j moves nothing. -/
example : threeStates.Regression (1 / 3) (1 / 3) := by
  constructor <;> norm_num [OwnImpact.ret, OwnImpact.seen, threeStates, integral_count, Fin.sum_univ_succ]

/-- The authors' explanation: if the book is seen completely, without an error, nothing is left for the other assets to explain. -/
theorem no_error_no_cross_term (M : OwnImpact P) {own cross : ℝ} (fit : M.Regression own cross) (complete : ∫ ω, M.error ω ^ 2 ∂P = 0)
    (distinct : (∫ ω, M.flow ω * M.other ω ∂P) ^ 2 < (∫ ω, M.flow ω ^ 2 ∂P) * ∫ ω, M.other ω ^ 2 ∂P) : cross = 0 := by
  have := cross_term_is_measurement_error M fit
  rw [complete, mul_zero, add_zero] at this
  exact (mul_eq_zero.1 this).resolve_right (by linarith)

/-! ## Money -/

/-- What market orders earn on average in a minute: `position` is 1, -1 or 0, the price moves by `move`, and every minute with a position costs
`cost`: the way through the book, in and out, and two fees. -/
noncomputable def profit (P : Measure Ω) (position move : Ω → ℝ) (cost : ℝ) : ℝ :=
  (∫ ω, position ω * move ω ∂P) - cost * ∫ ω, position ω ^ 2 ∂P

/-- A round trip pays exactly when the move it catches exceeds its cost. The catch is the average over the minutes with a position. -/
theorem pays_iff (position move : Ω → ℝ) (cost : ℝ) (trades : 0 < ∫ ω, position ω ^ 2 ∂P) :
    0 < profit P position move cost ↔ cost < (∫ ω, position ω * move ω ∂P) / ∫ ω, position ω ^ 2 ∂P := by
  rw [profit, sub_pos, lt_div_iff₀ trades]

/-- Cauchy and Schwarz for averages. -/
theorem average_of_product {f g : Ω → ℝ} (hf : MemLp f 2 P) (hg : MemLp g 2 P) :
    (∫ ω, f ω * g ω ∂P) ^ 2 ≤ (∫ ω, f ω ^ 2 ∂P) * ∫ ω, g ω ^ 2 ∂P := by
  have fg : Integrable (fun ω => f ω * g ω) P := hf.integrable_mul hg
  have key (t : ℝ) : 0 ≤ (∫ ω, g ω ^ 2 ∂P) * (t * t) + (2 * ∫ ω, f ω * g ω ∂P) * t + ∫ ω, f ω ^ 2 ∂P := by
    have expand : (fun ω => (f ω + t * g ω) ^ 2) = fun ω => f ω ^ 2 + (2 * t) * (f ω * g ω) + (t * t) * g ω ^ 2 := by
      funext ω; ring
    have := integral_nonneg (μ := P) (f := fun ω => (f ω + t * g ω) ^ 2) fun ω => sq_nonneg _
    have ff := hf.integrable_sq
    have gg := hg.integrable_sq
    rw [expand, integral_add (by fun_prop) (gg.const_mul _), integral_add ff (fg.const_mul _), integral_const_mul,
      integral_const_mul] at this
    linarith
  have := discrim_le_zero key
  rw [discrim] at this
  nlinarith

/-- **What trading needs.** The move is the sum of a part that can be known before the minute and a surprise that is unrelated to any position. If
market orders earn money, the average square of the part that can be known exceeds the square of the cost, times the share of minutes with a position.
No choice of the minutes avoids this condition. -/
theorem trading_needs_skill {position known surprise : Ω → ℝ} {cost : ℝ} (hp : MemLp position 2 P) (hk : MemLp known 2 P)
    (hs : MemLp surprise 2 P) (unknown : ∫ ω, position ω * surprise ω ∂P = 0) (costly : 0 ≤ cost)
    (trades : 0 < ∫ ω, position ω ^ 2 ∂P) (pays : 0 < profit P position (fun ω => known ω + surprise ω) cost) :
    cost ^ 2 * ∫ ω, position ω ^ 2 ∂P < ∫ ω, known ω ^ 2 ∂P := by
  have split : ∫ ω, position ω * (known ω + surprise ω) ∂P = ∫ ω, position ω * known ω ∂P := by
    have pk : Integrable (fun ω => position ω * known ω) P := hp.integrable_mul hk
    have ps : Integrable (fun ω => position ω * surprise ω) P := hp.integrable_mul hs
    simp only [mul_add]
    rw [integral_add pk ps, unknown, add_zero]
  rw [profit, split, sub_pos] at pays
  have bound := average_of_product hp hk
  have square : (cost * ∫ ω, position ω ^ 2 ∂P) ^ 2 < (∫ ω, position ω * known ω ∂P) ^ 2 :=
    pow_lt_pow_left₀ pays (mul_nonneg costly trades.le) two_ne_zero
  have : (∫ ω, position ω ^ 2 ∂P) * (cost ^ 2 * ∫ ω, position ω ^ 2 ∂P) < (∫ ω, position ω ^ 2 ∂P) * ∫ ω, known ω ^ 2 ∂P := by
    calc _ = (cost * ∫ ω, position ω ^ 2 ∂P) ^ 2 := by ring
      _ < _ := square
      _ ≤ _ := bound
  exact lt_of_mul_lt_mul_left this trades.le

end IntegratedCrossOfi
