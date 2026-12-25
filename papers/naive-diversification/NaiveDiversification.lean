module

public import Mathlib.Algebra.Order.Star.Real
public import Mathlib.Analysis.Matrix.MeasurableSpace
public import Mathlib.Analysis.Matrix.PosDef
public import Mathlib.MeasureTheory.Function.L2Space
public import Mathlib.Probability.Distributions.Gaussian.Real
public import Mathlib.Probability.Independence.Integration

/-!
# DeMiguel, Garlappi and Uppal (2009), Proposition 1: how many months does optimisation need?

An investor who knew the average returns and the covariances could hold the best portfolio. In truth they are
estimated from `M` past months. The mistakes cost more, on average, than the plain mistake of equal weights, unless the
best portfolio is so much better that its advantage exceeds the number of assets divided by the number of months.

Expected loss, `S*`, `S_ew`, `k` and `h` are those of section 4 and appendix B of the paper.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Matrix Finset

namespace NaiveDiversification

variable {Asset : Type*} [Fintype Asset]

/-- What nobody knows exactly: average returns above Treasury bills (`μ`) and their covariances (`Σ`, invertible). -/
structure Truth (Asset : Type*) [Fintype Asset] where
  mean : Asset → ℝ
  risk : Matrix Asset Asset ℝ
  risk_posDef : risk.PosDef

namespace Truth

variable (T : Truth Asset)

/-- Equation (18): average return minus a penalty for risk, for an investor with risk aversion `γ` who holds `x`;
what is not in `x` is in Treasury bills. -/
noncomputable def utility (γ : ℝ) (x : Asset → ℝ) : ℝ := x ⬝ᵥ T.mean - γ / 2 * (x ⬝ᵥ T.risk *ᵥ x)

variable [DecidableEq Asset] in
/-- The best portfolio, `x* = Σ⁻¹ μ / γ`. -/
noncomputable def best (γ : ℝ) : Asset → ℝ := γ⁻¹ • (T.risk⁻¹ *ᵥ T.mean)

variable [DecidableEq Asset] in
/-- `S*²`: the square of the highest Sharpe ratio, `μ' Σ⁻¹ μ`. -/
noncomputable def bestSharpeSq : ℝ := T.mean ⬝ᵥ T.risk⁻¹ *ᵥ T.mean

/-- `S_ew²`: the square of the Sharpe ratio of equal weights. -/
noncomputable def equalSharpeSq : ℝ := ((1 : Asset → ℝ) ⬝ᵥ T.mean) ^ 2 / ((1 : Asset → ℝ) ⬝ᵥ T.risk *ᵥ 1)

theorem risk_comm (x y : Asset → ℝ) : x ⬝ᵥ T.risk *ᵥ y = y ⬝ᵥ T.risk *ᵥ x := by
  have symmetric : T.riskᵀ = T.risk := by simpa using T.risk_posDef.1.eq
  rw [dotProduct_mulVec, dotProduct_comm, ← mulVec_transpose, symmetric]

variable [DecidableEq Asset]

theorem risk_mul_inv : T.risk * T.risk⁻¹ = 1 :=
  mul_nonsing_inv _ ((isUnit_iff_isUnit_det _).mp T.risk_posDef.isUnit)

theorem inv_mul_risk : T.risk⁻¹ * T.risk = 1 :=
  nonsing_inv_mul _ ((isUnit_iff_isUnit_det _).mp T.risk_posDef.isUnit)

/-- Any portfolio falls short of the best one by its squared distance from it, measured in risk. -/
theorem utility_eq {γ : ℝ} (hγ : 0 < γ) (x : Asset → ℝ) :
    T.utility γ x = T.bestSharpeSq / (2 * γ) - γ / 2 * ((x - T.best γ) ⬝ᵥ T.risk *ᵥ (x - T.best γ)) := by
  have risk_best : T.risk *ᵥ T.best γ = γ⁻¹ • T.mean := by
    rw [best, mulVec_smul, mulVec_mulVec, risk_mul_inv, one_mulVec]
  have cross : T.best γ ⬝ᵥ T.risk *ᵥ x = γ⁻¹ * (x ⬝ᵥ T.mean) := by
    rw [risk_comm, risk_best, dotProduct_smul, smul_eq_mul]
  have square : T.best γ ⬝ᵥ T.mean = γ⁻¹ * T.bestSharpeSq := by
    rw [best, smul_dotProduct, smul_eq_mul, dotProduct_comm, bestSharpeSq]
  rw [mulVec_sub, sub_dotProduct, dotProduct_sub, dotProduct_sub, cross, risk_best, dotProduct_smul, dotProduct_smul,
    square, smul_eq_mul, smul_eq_mul, utility]
  field_simp
  ring

theorem bestSharpeSq_nonneg : 0 ≤ T.bestSharpeSq := by
  simpa [bestSharpeSq] using T.risk_posDef.inv.posSemidef.dotProduct_mulVec_nonneg T.mean

/-- Equation (21): what is lost, on average, by holding `x`, which may depend on the data `ω`. -/
noncomputable def expectedLoss {Ω : Type*} [MeasurableSpace Ω] (P : Measure Ω) (γ : ℝ) (x : Ω → Asset → ℝ) : ℝ :=
  T.utility γ (T.best γ) - ∫ ω, T.utility γ (x ω) ∂P

theorem utility_best {γ : ℝ} (hγ : 0 < γ) : T.utility γ (T.best γ) = T.bestSharpeSq / (2 * γ) := by
  simp [T.utility_eq hγ]

/-- **What estimation costs.** Whatever the data and the rule that turns them into a portfolio, the expected loss is the average squared distance from
the best portfolio, measured in risk, times half of the risk aversion. A rule that ignores the data, such as equal weights, is always wrong by the
same amount; a rule that uses them is wrong by a new amount every time. -/
theorem expected_loss_is_distance {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P] {γ : ℝ}
    (hγ : 0 < γ) {x : Ω → Asset → ℝ} (square : ∀ i, MemLp (fun ω => x ω i) 2 P) :
    T.expectedLoss P γ x = γ / 2 * ∫ ω, (x ω - T.best γ) ⬝ᵥ T.risk *ᵥ (x ω - T.best γ) ∂P := by
  have part (i : Asset) : MemLp (fun ω => x ω i - T.best γ i) 2 P := (square i).sub (memLp_const _)
  have distance : Integrable (fun ω => (x ω - T.best γ) ⬝ᵥ T.risk *ᵥ (x ω - T.best γ)) P := by
    simp only [dotProduct, mulVec, mul_sum, Pi.sub_apply]
    exact integrable_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ =>
      (part i).integrable_mul ((part j).const_mul (T.risk i j))
  rw [expectedLoss, T.utility_best hγ, integral_congr_ae (ae_of_all P fun ω => T.utility_eq hγ (x ω)),
    integral_sub (integrable_const _) (distance.const_mul _), integral_const, integral_const_mul, probReal_univ, one_smul,
    sub_sub_cancel]

omit [DecidableEq Asset] in
theorem equal_risk_pos [Nonempty Asset] : 0 < (1 : Asset → ℝ) ⬝ᵥ T.risk *ᵥ 1 := by
  simpa using T.risk_posDef.dotProduct_mulVec_pos (x := (1 : Asset → ℝ)) one_ne_zero

omit [DecidableEq Asset] in
/-- Equal weights, whatever the share `c` that goes into every asset, give at most `S_ew² / 2γ`. -/
theorem equal_is_worse_iff [Nonempty Asset] {γ : ℝ} (hγ : 0 < γ) (u : ℝ) :
    (∀ c : ℝ, T.utility γ (c • 1) < u) ↔ T.equalSharpeSq / (2 * γ) < u := by
  have positive := T.equal_risk_pos
  have value (c : ℝ) : T.utility γ (c • 1) = T.equalSharpeSq / (2 * γ) - γ / 2 * ((1 : Asset → ℝ) ⬝ᵥ T.risk *ᵥ 1)
      * (c - ((1 : Asset → ℝ) ⬝ᵥ T.mean) / (γ * ((1 : Asset → ℝ) ⬝ᵥ T.risk *ᵥ 1))) ^ 2 := by
    simp only [utility, equalSharpeSq, mulVec_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul]
    field_simp
    ring
  constructor
  · intro all
    have := all (((1 : Asset → ℝ) ⬝ᵥ T.mean) / (γ * ((1 : Asset → ℝ) ⬝ᵥ T.risk *ᵥ 1)))
    rw [value] at this
    simpa using this
  · intro above c
    rw [value]
    have : 0 ≤ γ / 2 * ((1 : Asset → ℝ) ⬝ᵥ T.risk *ᵥ 1)
        * (c - ((1 : Asset → ℝ) ⬝ᵥ T.mean) / (γ * ((1 : Asset → ℝ) ⬝ᵥ T.risk *ᵥ 1))) ^ 2 := by positivity
    linarith

end Truth

variable {Ω Month : Type*} [MeasurableSpace Ω] [Fintype Month] [DecidableEq Month]

/-- The average return of each asset in the months of the estimation window. -/
noncomputable def average (r : Month → Asset → Ω → ℝ) (ω : Ω) (i : Asset) : ℝ := (∑ t, r t i ω) / Fintype.card Month

/-- What the investor sees and does. Returns of different months are uncorrelated and have the true averages and
covariances. `precision` is the estimate of `Σ⁻¹`. It is independent of the average returns and has the shape
of `Σ⁻¹`, up to a factor `level`; `spread` measures how much it varies. For normal returns both hold, and
`normal_returns` below gives the two numbers; if the covariances are known, both numbers are one. -/
structure Window (P : Measure Ω) (T : Truth Asset) (Month : Type*) [Fintype Month] [DecidableEq Month] [DecidableEq Asset] where
  excess : Month → Asset → Ω → ℝ
  excess_mem : ∀ t i, MemLp (excess t i) 2 P
  excess_mean : ∀ t i, ∫ ω, excess t i ω ∂P = T.mean i
  excess_risk : ∀ s t i j, ∫ ω, (excess s i ω - T.mean i) * (excess t j ω - T.mean j) ∂P = if s = t then T.risk i j else 0
  precision : Ω → Matrix Asset Asset ℝ
  precision_mem : ∀ i j, MemLp (fun ω => precision ω i j) 2 P
  independent : average excess ⟂ᵢ[P] precision
  level : ℝ
  spread : ℝ
  precision_mean : ∀ i j, ∫ ω, precision ω i j ∂P = level * T.risk⁻¹ i j
  precision_square : ∀ i j, ∫ ω, ((precision ω)ᵀ * T.risk * precision ω) i j ∂P = spread * T.risk⁻¹ i j

namespace Window

variable {P : Measure Ω} [IsProbabilityMeasure P] {T : Truth Asset} [DecidableEq Asset] (w : Window P T Month)

omit [IsProbabilityMeasure P] in
theorem average_mem (i : Asset) : MemLp (fun ω => average w.excess ω i) 2 P := by
  simpa only [average, div_eq_inv_mul] using (memLp_finsetSum univ fun t _ => w.excess_mem t i).const_mul (Fintype.card Month : ℝ)⁻¹

theorem average_mean [Nonempty Month] (i : Asset) : ∫ ω, average w.excess ω i ∂P = T.mean i := by
  have months : (Fintype.card Month : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  simp only [average, integral_div]
  rw [integral_finsetSum _ fun t _ => (w.excess_mem t i).integrable one_le_two]
  simp only [w.excess_mean, sum_const, card_univ, nsmul_eq_mul]
  field_simp

theorem average_product [Nonempty Month] (i j : Asset) :
    ∫ ω, average w.excess ω i * average w.excess ω j ∂P = T.mean i * T.mean j + T.risk i j / Fintype.card Month := by
  have months : (Fintype.card Month : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have centred (t : Month) (i : Asset) : MemLp (fun ω => w.excess t i ω - T.mean i) 2 P :=
    (w.excess_mem t i).sub (memLp_const _)
  have expand : (fun ω => average w.excess ω i * average w.excess ω j) = fun ω =>
      (∑ s, ∑ t, (w.excess s i ω - T.mean i) * (w.excess t j ω - T.mean j)) / (Fintype.card Month * Fintype.card Month)
        + T.mean j * average w.excess ω i + T.mean i * average w.excess ω j - T.mean i * T.mean j := by
    funext ω
    rw [← sum_mul_sum]
    simp only [average, sum_sub_distrib, sum_const, card_univ, nsmul_eq_mul]
    field_simp
    ring
  have pair (s t : Month) : Integrable (fun ω => (w.excess s i ω - T.mean i) * (w.excess t j ω - T.mean j)) P :=
    (centred s i).integrable_mul (centred t j)
  have pairs : Integrable (fun ω => ∑ s, ∑ t, (w.excess s i ω - T.mean i) * (w.excess t j ω - T.mean j)) P :=
    integrable_finsetSum _ fun s _ => integrable_finsetSum _ fun t _ => pair s t
  have ai := ((w.average_mem i).integrable one_le_two).const_mul (T.mean j)
  have aj := ((w.average_mem j).integrable one_le_two).const_mul (T.mean i)
  rw [expand, integral_sub (by fun_prop) (integrable_const _), integral_add (by fun_prop) aj,
    integral_add (by fun_prop) ai, integral_div,
    integral_finsetSum _ fun s _ => integrable_finsetSum _ fun t _ => pair s t]
  simp only [integral_finsetSum _ fun t _ => pair _ t, w.excess_risk, sum_ite_eq, mem_univ,
    ite_true, sum_const, card_univ, nsmul_eq_mul, integral_const_mul, w.average_mean, integral_const, probReal_univ,
    one_smul]
  field_simp
  ring

/-- The sample-based mean-variance portfolio: estimates in the place of the truth. -/
noncomputable def weights (γ : ℝ) (ω : Ω) : Asset → ℝ := γ⁻¹ • (w.precision ω *ᵥ average w.excess ω)

theorem expected_return [Nonempty Month] :
    Integrable (fun ω => (w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.mean) P ∧
    ∫ ω, (w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.mean ∂P = w.level * T.bestSharpeSq := by
  have entry (i j : Asset) : Integrable (fun ω => w.precision ω i j * average w.excess ω j * T.mean i) P :=
    ((w.precision_mem i j).integrable_mul (w.average_mem j)).mul_const _
  have apart (i j : Asset) : (fun ω => w.precision ω i j) ⟂ᵢ[P] (fun ω => average w.excess ω j) :=
    w.independent.symm.comp (φ := fun A : Matrix Asset Asset ℝ => A i j) (ψ := fun m : Asset → ℝ => m j)
      (by fun_prop) (by fun_prop)
  have value (i j : Asset) : ∫ ω, w.precision ω i j * average w.excess ω j * T.mean i ∂P
      = w.level * (T.mean i * (T.risk⁻¹ i j * T.mean j)) := by
    rw [integral_mul_const, (apart i j).integral_fun_mul_eq_mul_integral (w.precision_mem i j).aestronglyMeasurable
      (w.average_mem j).aestronglyMeasurable, w.precision_mean, w.average_mean]
    ring
  have expand : (fun ω => (w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.mean) = fun ω =>
      ∑ i, ∑ j, w.precision ω i j * average w.excess ω j * T.mean i := by
    funext ω
    simp only [dotProduct, mulVec, sum_mul]
  rw [expand]
  refine ⟨integrable_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => entry i j, ?_⟩
  rw [integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => entry i j]
  simp only [integral_finsetSum _ fun j _ => entry _ j, value, Truth.bestSharpeSq, dotProduct, mulVec, mul_sum]

theorem expected_risk [Nonempty Month] :
    Integrable (fun ω => (w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.risk *ᵥ (w.precision ω *ᵥ average w.excess ω)) P ∧
    ∫ ω, (w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.risk *ᵥ (w.precision ω *ᵥ average w.excess ω) ∂P
      = w.spread * (T.bestSharpeSq + Fintype.card Asset / Fintype.card Month) := by
  have two (i j : Asset) : Integrable (fun ω => average w.excess ω i * average w.excess ω j) P :=
    (w.average_mem i).integrable_mul (w.average_mem j)
  have square (i j : Asset) : Integrable (fun ω => ((w.precision ω)ᵀ * T.risk * w.precision ω) i j) P := by
    simp only [Matrix.mul_apply, transpose_apply, sum_mul]
    exact integrable_finsetSum _ fun b _ => integrable_finsetSum _ fun a _ =>
      ((w.precision_mem a i).mul_const (T.risk a b)).integrable_mul (w.precision_mem b j)
  have apart (i j : Asset) : (fun ω => average w.excess ω i * average w.excess ω j) ⟂ᵢ[P]
      (fun ω => ((w.precision ω)ᵀ * T.risk * w.precision ω) i j) := by
    refine w.independent.comp (φ := fun m : Asset → ℝ => m i * m j)
      (ψ := fun A : Matrix Asset Asset ℝ => (Aᵀ * T.risk * A) i j) (by fun_prop) ?_
    simp only [Matrix.mul_apply, transpose_apply]
    fun_prop
  have entry (i j : Asset) : Integrable (fun ω => average w.excess ω i * average w.excess ω j
      * ((w.precision ω)ᵀ * T.risk * w.precision ω) i j) P := (apart i j).integrable_mul (two i j) (square i j)
  have value (i j : Asset) : ∫ ω, average w.excess ω i * average w.excess ω j
      * ((w.precision ω)ᵀ * T.risk * w.precision ω) i j ∂P
      = w.spread * (T.mean i * (T.risk⁻¹ i j * T.mean j)) + w.spread / Fintype.card Month * (T.risk⁻¹ i j * T.risk j i) := by
    rw [(apart i j).integral_fun_mul_eq_mul_integral (two i j).aestronglyMeasurable (square i j).aestronglyMeasurable,
      w.average_product, w.precision_square, show T.risk i j = T.risk j i from T.risk_posDef.1.apply j i |>.symm ▸ rfl]
    ring
  have expand : (fun ω => (w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.risk *ᵥ (w.precision ω *ᵥ average w.excess ω)) = fun ω =>
      ∑ i, ∑ j, average w.excess ω i * average w.excess ω j * ((w.precision ω)ᵀ * T.risk * w.precision ω) i j := by
    funext ω
    have move (A : Matrix Asset Asset ℝ) (m : Asset → ℝ) : (A *ᵥ m) ⬝ᵥ T.risk *ᵥ (A *ᵥ m) = m ⬝ᵥ (Aᵀ * T.risk * A) *ᵥ m := by
      rw [← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec m, vecMul_transpose]
    rw [move]
    simp only [dotProduct, mulVec, mul_sum]
    exact sum_congr rfl fun i _ => sum_congr rfl fun j _ => by ring
  have trace : ∑ i, ∑ j, T.risk⁻¹ i j * T.risk j i = Fintype.card Asset := by
    simp only [← Matrix.mul_apply, T.inv_mul_risk, one_apply_eq, sum_const, card_univ, nsmul_eq_mul, mul_one]
  have best : ∑ i, ∑ j, w.spread * (T.mean i * (T.risk⁻¹ i j * T.mean j)) = w.spread * T.bestSharpeSq := by
    simp only [Truth.bestSharpeSq, dotProduct, mulVec, mul_sum]
  have noise : ∑ i, ∑ j, w.spread / Fintype.card Month * (T.risk⁻¹ i j * T.risk j i)
      = w.spread / Fintype.card Month * Fintype.card Asset := by simp only [← mul_sum, trace]
  rw [expand]
  refine ⟨integrable_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => entry i j, ?_⟩
  rw [integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => entry i j]
  simp only [integral_finsetSum _ fun j _ => entry _ j, value, sum_add_distrib, best, noise]
  ring

theorem expected_utility [Nonempty Month] {γ : ℝ} (hγ : 0 < γ) :
    ∫ ω, T.utility γ (w.weights γ ω) ∂P
      = ((2 * w.level - w.spread) * T.bestSharpeSq - w.spread * (Fintype.card Asset / Fintype.card Month)) / (2 * γ) := by
  obtain ⟨gain_integrable, gain⟩ := w.expected_return
  obtain ⟨risk_integrable, risk⟩ := w.expected_risk
  have expand : (fun ω => T.utility γ (w.weights γ ω)) = fun ω =>
      γ⁻¹ * ((w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.mean)
        - (2 * γ)⁻¹ * ((w.precision ω *ᵥ average w.excess ω) ⬝ᵥ T.risk *ᵥ (w.precision ω *ᵥ average w.excess ω)) := by
    funext ω
    simp only [Truth.utility, weights, mulVec_smul, smul_dotProduct, dotProduct_smul, smul_eq_mul]
    field_simp
  rw [expand, integral_sub (gain_integrable.const_mul _) (risk_integrable.const_mul _), integral_const_mul, integral_const_mul,
    gain, risk]
  field_simp
  ring

/-- `k` of equation (25): the part of `S*²` that survives when the covariances are estimated. -/
def k : ℝ := 2 * w.level - w.spread

/-- `h` of equation (27): the price of estimating the averages of `N` assets from `M` months. -/
noncomputable def h : ℝ := w.spread * (Fintype.card Asset / Fintype.card Month)

/-- **Proposition 1 of the paper.** Optimising on past data has a smaller expected loss than equal weights in any
amount `c` if and only if `k S*² - S_ew² - h > 0`. -/
theorem proposition_one [Nonempty Month] [Nonempty Asset] {γ : ℝ} (hγ : 0 < γ) :
    (∀ c : ℝ, T.expectedLoss P γ (w.weights γ) < T.expectedLoss P γ fun _ => c • 1) ↔
      0 < w.k * T.bestSharpeSq - T.equalSharpeSq - w.h := by
  simp only [Truth.expectedLoss, sub_lt_sub_iff_left, integral_const, probReal_univ, one_smul]
  rw [w.expected_utility hγ, T.equal_is_worse_iff hγ, lt_div_iff₀ (by positivity), div_mul_cancel₀ _ (by positivity), k, h]
  constructor <;> intro h <;> linarith

omit [IsProbabilityMeasure P] in
/-- For normal returns the estimate of `Σ⁻¹` follows an inverse Wishart law, whose first two moments are the ones
assumed here. Then `k` and `h` are those printed in the paper. -/
theorem normal_returns {N M : ℝ} (assets : N = Fintype.card Asset) (months : M = Fintype.card Month) (enough : N + 4 < M)
    (level : w.level = M / (M - N - 2))
    (spread : w.spread = M ^ 2 * (M - 2) / ((M - N - 1) * (M - N - 2) * (M - N - 4))) :
    w.k = M / (M - N - 2) * (2 - M * (M - 2) / ((M - N - 1) * (M - N - 4))) ∧
      w.h = N * M * (M - 2) / ((M - N - 1) * (M - N - 2) * (M - N - 4)) := by
  have positive : 0 < M := by
    have : (0 : ℝ) ≤ N := assets ▸ Nat.cast_nonneg _
    linarith
  have one : M - N - 1 ≠ 0 := by linarith
  have two : M - N - 2 ≠ 0 := by linarith
  have four : M - N - 4 ≠ 0 := by linarith
  rw [k, h, level, spread, ← assets, ← months]
  constructor <;> field_simp

/-- An estimate that is not too small on average must vary at least this much. -/
theorem spread_bound [Nonempty Asset] : 2 * w.level - 1 ≤ w.spread := by
  obtain ⟨i⟩ := ‹Nonempty Asset›
  have entry (ω : Ω) : 0 ≤ ((w.precision ω)ᵀ * T.risk * w.precision ω) i i - 2 * w.precision ω i i + T.risk⁻¹ i i := by
    have square := (T.risk_posDef.posSemidef.conjTranspose_mul_mul_same (w.precision ω - T.risk⁻¹)).diag_nonneg (i := i)
    have symmetric : (T.risk⁻¹)ᵀ = T.risk⁻¹ := by simpa using T.risk_posDef.inv.1.eq
    have expand : (w.precision ω - T.risk⁻¹)ᴴ * T.risk * (w.precision ω - T.risk⁻¹)
        = (w.precision ω)ᵀ * T.risk * w.precision ω - (w.precision ω)ᵀ - w.precision ω + T.risk⁻¹ := by
      rw [conjTranspose_eq_transpose_of_trivial, transpose_sub, symmetric]
      simp only [sub_mul, mul_sub, Matrix.mul_assoc, T.risk_mul_inv, mul_one]
      rw [← Matrix.mul_assoc T.risk⁻¹, T.inv_mul_risk, one_mul]
      abel
    rw [expand] at square
    simp only [Matrix.add_apply, Matrix.sub_apply, transpose_apply] at square
    linarith
  have square : Integrable (fun ω => ((w.precision ω)ᵀ * T.risk * w.precision ω) i i) P := by
    simp only [Matrix.mul_apply, transpose_apply, sum_mul]
    exact integrable_finsetSum _ fun b _ => integrable_finsetSum _ fun a _ =>
      ((w.precision_mem a i).mul_const (T.risk a b)).integrable_mul (w.precision_mem b i)
  have linear : Integrable (fun ω => 2 * w.precision ω i i) P := ((w.precision_mem i i).integrable one_le_two).const_mul 2
  have total : 0 ≤ ∫ ω, ((w.precision ω)ᵀ * T.risk * w.precision ω) i i - 2 * w.precision ω i i + T.risk⁻¹ i i ∂P :=
    integral_nonneg fun ω => entry ω
  rw [integral_add (by fun_prop) (integrable_const _), integral_sub square linear, integral_const_mul, w.precision_square,
    w.precision_mean, integral_const, probReal_univ, one_smul] at total
  have positive : 0 < T.risk⁻¹ i i := T.risk_posDef.inv.diag_pos
  nlinarith

/-- The advantage of the best portfolio must exceed assets divided by months. The covariances may be known or
estimated; `honest` says that the estimate of `Σ⁻¹` is not too small on average, as for normal returns. -/
theorem months_needed [Nonempty Month] [Nonempty Asset] {γ : ℝ} (hγ : 0 < γ) (honest : 1 ≤ w.level)
    (wins : ∀ c : ℝ, T.expectedLoss P γ (w.weights γ) < T.expectedLoss P γ fun _ => c • 1) :
    T.equalSharpeSq + Fintype.card Asset / Fintype.card Month < T.bestSharpeSq := by
  have gap := (w.proposition_one hγ).mp wins
  have bound := w.spread_bound
  have best : 0 ≤ T.bestSharpeSq := T.bestSharpeSq_nonneg
  rw [k, h] at gap
  have noise : (0 : ℝ) ≤ Fintype.card Asset / Fintype.card Month := by positivity
  nlinarith [mul_nonneg (sub_nonneg.mpr bound) best, mul_nonneg (show 0 ≤ w.spread - 1 by linarith) noise]

/-- **The number in the abstract.** With the Sharpe ratios of the US market in panel E of Figure 1, 0.15 for the best portfolio and 0.12 for equal
weights, optimising beats equal weights only after more than 3000 months with 25 assets and more than 6000 with 50, if the estimate is not shrunk
(`honest`, as above). -/
theorem thousands_of_months [Nonempty Month] [Nonempty Asset] {γ : ℝ} (hγ : 0 < γ) (honest : 1 ≤ w.level)
    (best : T.bestSharpeSq = 0.15 ^ 2) (equal : T.equalSharpeSq = 0.12 ^ 2)
    (wins : ∀ c : ℝ, T.expectedLoss P γ (w.weights γ) < T.expectedLoss P γ fun _ => c • 1) :
    (Fintype.card Asset = 25 → 3087 ≤ Fintype.card Month) ∧ (Fintype.card Asset = 50 → 6173 ≤ Fintype.card Month) := by
  have need := w.months_needed hγ honest wins
  have months : (0 : ℝ) < Fintype.card Month := Nat.cast_pos.mpr Fintype.card_pos
  rw [best, equal] at need
  constructor <;> intro n <;> rw [n] at need <;> by_contra few <;> push Not at few
  · have few : (Fintype.card Month : ℝ) ≤ 3086 := by exact_mod_cast Nat.le_of_lt_succ few
    have : (25 : ℝ) / 3086 ≤ 25 / Fintype.card Month := div_le_div_of_nonneg_left (by norm_num) months few
    norm_num at need this
    linarith
  · have few : (Fintype.card Month : ℝ) ≤ 6172 := by exact_mod_cast Nat.le_of_lt_succ few
    have : (50 : ℝ) / 6172 ≤ 50 / Fintype.card Month := div_le_div_of_nonneg_left (by norm_num) months few
    norm_num at need this
    linarith

end Window

section Example

/-! ### The assumptions can be true

Normal returns and known covariances satisfy every assumption, for any number of assets and months. With 25 assets
and 3087 months, the first number that `thousands_of_months` allows, optimising does win. -/

/-- Independent standard normal shocks, one per month and asset. -/
noncomputable abbrev shocks (Asset Month : Type*) [Fintype Asset] [Fintype Month] : Measure (Month × Asset → ℝ) :=
  Measure.pi fun _ => gaussianReal 0 1

variable [DecidableEq Asset]

omit [DecidableEq Month] [DecidableEq Asset] in
theorem shock_mem (a : Month × Asset) : MemLp (fun z : Month × Asset → ℝ => z a) 2 (shocks Asset Month) :=
  (memLp_id_gaussianReal 2).comp_measurePreserving (measurePreserving_eval (fun _ : Month × Asset => gaussianReal 0 1) a)

omit [DecidableEq Month] [DecidableEq Asset] in
theorem shock_mean (a : Month × Asset) : ∫ z, z a ∂shocks Asset Month = 0 := by
  rw [shocks, integral_eval (μ := fun _ : Month × Asset => gaussianReal 0 1), integral_id_gaussianReal]

theorem shock_product (a b : Month × Asset) : ∫ z, z a * z b ∂shocks Asset Month = if a = b then 1 else 0 := by
  split_ifs with same
  · subst same
    have square := variance_id_gaussianReal (μ := 0) (v := 1)
    rw [variance_eq_integral measurable_id.aemeasurable] at square
    simp only [id_eq, integral_id_gaussianReal, sub_zero, NNReal.coe_one] at square
    rw [shocks, integral_comp_eval (μ := fun _ : Month × Asset => gaussianReal 0 1) (f := fun x : ℝ => x * x) (by fun_prop)]
    simpa only [sq] using square
  · have apart := (iIndepFun_pi (μ := fun _ : Month × Asset => gaussianReal 0 1) (X := fun _ x => x)
      fun _ => measurable_id.aemeasurable).indepFun same
    rw [apart.integral_fun_mul_eq_mul_integral (shock_mem a).aestronglyMeasurable (shock_mem b).aestronglyMeasurable,
      shock_mean, zero_mul]

/-- Normal returns with the averages of `T` and covariances `A' A`, for an investor who knows the covariances. -/
noncomputable def knownRisk (T : Truth Asset) (A : Matrix Asset Asset ℝ) (loadings : Aᵀ * A = T.risk) :
    Window (shocks Asset Month) T Month where
  excess t i z := T.mean i + ∑ a, A a i * z (t, a)
  excess_mem t i := (memLp_const _).add (memLp_finsetSum _ fun a _ => (shock_mem (t, a)).const_mul (A a i))
  excess_mean t i := by
    have each (a : Asset) := ((shock_mem (Asset := Asset) (t, a)).integrable one_le_two).const_mul (A a i)
    rw [integral_add (integrable_const _) (integrable_finsetSum _ fun a _ => each a), integral_finsetSum _ fun a _ => each a]
    simp [integral_const_mul, shock_mean]
  excess_risk s t i j := by
    have each (a b : Asset) : Integrable (fun z : Month × Asset → ℝ => A a i * z (s, a) * (A b j * z (t, b))) (shocks Asset Month) :=
      ((shock_mem (s, a)).const_mul _).integrable_mul ((shock_mem (t, b)).const_mul _)
    have value (a b : Asset) : ∫ z : Month × Asset → ℝ, A a i * z (s, a) * (A b j * z (t, b)) ∂shocks Asset Month
        = if s = t then (if a = b then A a i * A b j else 0) else 0 := by
      simp only [mul_mul_mul_comm, integral_const_mul, shock_product, Prod.mk.injEq]
      split_ifs <;> simp_all
    simp only [add_sub_cancel_left, sum_mul_sum]
    rw [integral_finsetSum _ fun a _ => integrable_finsetSum _ fun b _ => each a b]
    simp only [integral_finsetSum _ fun b _ => each _ b, value, ← loadings, Matrix.mul_apply, transpose_apply]
    split_ifs <;> simp
  precision _ := T.risk⁻¹
  precision_mem _ _ := memLp_const _
  independent := indepFun_const_right _ _
  level := 1
  spread := 1
  precision_mean i j := by simp
  precision_square i j := by
    have symmetric : (T.risk⁻¹)ᵀ = T.risk⁻¹ := by simpa using T.risk_posDef.inv.1.eq
    simp [symmetric, T.inv_mul_risk]

/-- Twenty-five assets of equal risk; two of them earn more than the others and two earn less. -/
noncomputable def twentyFive : Truth (Fin 25) where
  mean i := 0.024 + if i < 2 then 0.045 else if i < 4 then -0.045 else 0
  risk := 1
  risk_posDef := PosDef.one

theorem twentyFive_best : twentyFive.bestSharpeSq = 0.15 ^ 2 := by
  simp only [Truth.bestSharpeSq, twentyFive, inv_one, one_mulVec, dotProduct, Fin.sum_univ_succ, Fin.sum_univ_zero]
  norm_num [Fin.lt_def]

theorem twentyFive_equal : twentyFive.equalSharpeSq = 0.12 ^ 2 := by
  simp only [Truth.equalSharpeSq, twentyFive, one_mulVec, dotProduct, Pi.one_apply, one_mul, Fin.sum_univ_succ, Fin.sum_univ_zero]
  norm_num [Fin.lt_def]

/-- The bound is sharp: with known covariances, 3087 months are enough. -/
theorem bound_is_reached {γ : ℝ} (hγ : 0 < γ) :
    let w : Window (shocks (Fin 25) (Fin 3087)) twentyFive (Fin 3087) := knownRisk twentyFive 1 (by simp [twentyFive])
    ∀ c : ℝ, twentyFive.expectedLoss (shocks (Fin 25) (Fin 3087)) γ (w.weights γ)
      < twentyFive.expectedLoss (shocks (Fin 25) (Fin 3087)) γ fun _ => c • 1 := by
  intro w
  rw [w.proposition_one hγ, twentyFive_best, twentyFive_equal]
  simp only [Window.k, Window.h, w, knownRisk, Fintype.card_fin]
  norm_num

end Example

end NaiveDiversification
