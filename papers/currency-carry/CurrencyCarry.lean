module

public import Mathlib.Probability.Distributions.Gaussian.Real
public import Mathlib.Probability.Independence.Integration

/-!
# Lustig, Roussanov and Verdelhan (2011), section 4: what does the carry trade pay for?

Every country has a discount factor: the value today of one unit of money next month. It moves with a shock of its own and with a world shock. Markets
are complete, so an exchange rate moves by the difference of two discount factors. Then lending in some currencies and borrowing in others pays a
premium for world risk only. The premium is positive only if the countries whose currencies are borrowed are the more exposed ones. If volatility
lowers interest rates, a country whose loading on world risk (its lasting sensitivity to the world shock) and whose present volatility are both at
least those of another has no higher rate. The converse, from a low rate to a high exposure, is not proved.

Two assumptions of the paper do not hold in markets: the shocks are normal, while carry returns have rare large
losses, and all countries share the same parameters except the loading.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace CurrencyCarry

variable {Ω Country : Type*} [MeasurableSpace Ω]

/-- The shocks of one month, independent and standard normal: `none` is the world shock `uʷ`, and
`some i` is the shock `uⁱ` of country `i`. -/
structure Shocks (P : Measure Ω) (Country : Type*) where
  shock : Option Country → Ω → ℝ
  normal : ∀ k, HasLaw (shock k) (gaussianReal 0 1) P
  independent : iIndepFun shock P

/-- What is known at the start of the month. The parameters are common to all countries, except the
loading `delta` on world risk (Assumption 1 of the paper); `z` and `zWorld` are the volatility states of
the countries and of the world. -/
structure Economy (Country : Type*) where
  alpha : ℝ
  chi : ℝ
  gamma : ℝ
  kappa : ℝ
  delta : Country → ℝ
  z : Country → ℝ
  zWorld : ℝ
  gamma_nonneg : 0 ≤ gamma
  kappa_nonneg : 0 ≤ kappa
  delta_nonneg : ∀ i, 0 ≤ delta i
  z_nonneg : ∀ i, 0 ≤ z i
  zWorld_nonneg : 0 ≤ zWorld

/-- Average over a basket of currencies. -/
noncomputable def average (basket : Finset Country) (x : Country → ℝ) : ℝ := (∑ i ∈ basket, x i) / #basket

namespace Economy

variable (E : Economy Country) {P : Measure Ω} (S : Shocks P Country)

/-- Exposure of country `i` to its own shock, `√(γ zⁱ)`. -/
noncomputable def ownRisk (i : Country) : ℝ := √(E.gamma * E.z i)

/-- Exposure of country `i` to the world shock, `√(δⁱ zʷ + κ zⁱ)`. -/
noncomputable def worldRisk (i : Country) : ℝ := √(E.delta i * E.zWorld + E.kappa * E.z i)

/-- Log discount factor `mⁱ`: `-mⁱ = α + χ zⁱ + √(γ zⁱ) uⁱ + χ zʷ + √(δⁱ zʷ + κ zⁱ) uʷ`. -/
noncomputable def logDiscount (i : Country) (ω : Ω) : ℝ :=
  -(E.alpha + E.chi * E.z i + E.ownRisk i * S.shock (some i) ω + E.chi * E.zWorld + E.worldRisk i * S.shock none ω)

/-- Log interest rate: the discount factor of the country prices a loan that pays one unit for sure. -/
noncomputable def rate (i : Country) : ℝ := -Real.log (∫ ω, Real.exp (E.logDiscount S i ω) ∂P)

/-- Log excess return of a home investor who lends in currency `i`: the interest gap minus the fall of
the currency, which is `m - mⁱ` in complete markets. -/
noncomputable def excessReturn (home i : Country) (ω : Ω) : ℝ :=
  E.rate S i - E.rate S home - (E.logDiscount S home ω - E.logDiscount S i ω)

/-- Expected excess return in levels, the left side of equation (4.1): `E[rx] + Var[rx] / 2`. -/
noncomputable def premium (home i : Country) : ℝ :=
  ∫ ω, E.excessReturn S home i ω ∂P + Var[E.excessReturn S home i; P] / 2

/-- Return `hml` of the carry trade: lend in the basket `high`, borrow in the basket `low`. -/
noncomputable def carry (home : Country) (high low : Finset Country) (ω : Ω) : ℝ :=
  average high (fun i => E.excessReturn S home i ω) - average low fun i => E.excessReturn S home i ω

/-- The part of the carry trade that comes from the countries' own shocks. -/
noncomputable def ownNoise (high low : Finset Country) (ω : Ω) : ℝ :=
  average low (fun i => E.ownRisk i * S.shock (some i) ω) - average high fun i => E.ownRisk i * S.shock (some i) ω

theorem ownRisk_sq (i : Country) : E.ownRisk i ^ 2 = E.gamma * E.z i :=
  Real.sq_sqrt (mul_nonneg E.gamma_nonneg (E.z_nonneg i))

theorem worldRisk_sq (i : Country) : E.worldRisk i ^ 2 = E.delta i * E.zWorld + E.kappa * E.z i :=
  Real.sq_sqrt (add_nonneg (mul_nonneg (E.delta_nonneg i) E.zWorld_nonneg) (mul_nonneg E.kappa_nonneg (E.z_nonneg i)))

end Economy

/-! ### Weighted sums of the shocks -/

section Sums

variable {P : Measure Ω} (S : Shocks P Country)

theorem shock_mem (k : Option Country) : MemLp (S.shock k) 2 P :=
  (S.normal k).memLp (memLp_id_gaussianReal' 2 (by simp))

variable [Fintype Country] (a b : Option Country → ℝ)

theorem sum_mem : MemLp (fun ω => ∑ k, a k * S.shock k ω) 2 P :=
  memLp_finsetSum _ fun k _ => (shock_mem S k).const_mul (a k)

theorem sum_mean : ∫ ω, ∑ k, a k * S.shock k ω ∂P = 0 := by
  have := S.independent.isProbabilityMeasure
  rw [integral_finsetSum _ fun k _ => ((shock_mem S k).integrable one_le_two).const_mul (a k)]
  refine sum_eq_zero fun k _ => ?_
  rw [integral_const_mul, (S.normal k).integral_eq, integral_id_gaussianReal, mul_zero]

theorem sum_variance : Var[fun ω => ∑ k, a k * S.shock k ω; P] = ∑ k, a k ^ 2 := by
  have := S.independent.isProbabilityMeasure
  have rewrite : (fun ω => ∑ k, a k * S.shock k ω) = ∑ k, fun ω => a k * S.shock k ω := by
    funext ω; simp
  rw [rewrite, IndepFun.variance_sum fun k _ => (shock_mem S k).const_mul (a k)]
  · refine sum_congr rfl fun k _ => ?_
    rw [variance_const_mul, (S.normal k).variance_eq, variance_id_gaussianReal]
    simp
  · intro i _ j _ different
    exact (S.independent.indepFun different).comp (measurable_const_mul (a i)) (measurable_const_mul (a j))

theorem sum_covariance : cov[fun ω => ∑ k, a k * S.shock k ω, fun ω => ∑ k, b k * S.shock k ω; P] = ∑ k, a k * b k := by
  have := S.independent.isProbabilityMeasure
  have both := variance_add (sum_mem S a) (sum_mem S b)
  have rewrite : ((fun ω => ∑ k, a k * S.shock k ω) + fun ω => ∑ k, b k * S.shock k ω)
      = fun ω => ∑ k, (a k + b k) * S.shock k ω := by
    funext ω; simp [add_mul, sum_add_distrib]
  rw [rewrite, sum_variance, sum_variance, sum_variance] at both
  simp only [add_sq, sum_add_distrib, mul_assoc, ← mul_sum] at both
  linarith

/-- The lognormal formula. -/
theorem sum_exp (c : ℝ) : ∫ ω, Real.exp (c + ∑ k, a k * S.shock k ω) ∂P = Real.exp (c + (∑ k, a k ^ 2) / 2) := by
  have product : ∫ ω, ∏ k, Real.exp (a k * S.shock k ω) ∂P = ∏ k, ∫ ω, Real.exp (a k * S.shock k ω) ∂P :=
    S.independent.integral_fun_prod_comp (f := fun k x => Real.exp (a k * x))
      (fun k => (S.normal k).aemeasurable) fun k => by fun_prop
  have one (k : Option Country) : ∫ ω, Real.exp (a k * S.shock k ω) ∂P = Real.exp (a k ^ 2 / 2) := by
    simpa [mgf] using mgf_gaussianReal (S.normal k) (a k)
  simp only [Real.exp_add, integral_const_mul, Real.exp_sum, product, one, sum_div]

end Sums

/-! ### One currency -/

variable [Fintype Country] [DecidableEq Country] {P : Measure Ω} (E : Economy Country) (S : Shocks P Country)

/-- Weights of a log discount factor on the shocks. -/
noncomputable def load (i : Country) : Option Country → ℝ
  | none => -E.worldRisk i
  | some j => if j = i then -E.ownRisk i else 0

theorem logDiscount_eq (i : Country) (ω : Ω) : E.logDiscount S i ω
    = -(E.alpha + E.chi * E.z i + E.chi * E.zWorld) + ∑ k, load E i k * S.shock k ω := by
  simp only [Economy.logDiscount, load, Fintype.sum_option, ite_mul, zero_mul, sum_ite_eq', mem_univ, ite_true]
  ring

/-- The interest rate of the paper: `rⁱ = α + (χ - (γ + κ) / 2) zⁱ + (χ - δⁱ / 2) zʷ`. -/
theorem rate_eq (i : Country) :
    E.rate S i = E.alpha + (E.chi - (E.gamma + E.kappa) / 2) * E.z i + (E.chi - E.delta i / 2) * E.zWorld := by
  have squares : ∑ k, load E i k ^ 2 = E.worldRisk i ^ 2 + E.ownRisk i ^ 2 := by simp [load, Fintype.sum_option, ite_pow]
  simp only [Economy.rate, logDiscount_eq, sum_exp, Real.log_exp, squares, E.ownRisk_sq, E.worldRisk_sq]
  ring

theorem excessReturn_eq (home i : Country) (ω : Ω) : E.excessReturn S home i ω
    = E.rate S i - E.rate S home + E.chi * (E.z home - E.z i) + ∑ k, (load E i k - load E home k) * S.shock k ω := by
  simp only [Economy.excessReturn, logDiscount_eq, sub_mul, sum_sub_distrib]
  ring

theorem excessReturn_mean (home i : Country) :
    ∫ ω, E.excessReturn S home i ω ∂P = E.rate S i - E.rate S home + E.chi * (E.z home - E.z i) := by
  have := S.independent.isProbabilityMeasure
  simp only [excessReturn_eq]
  rw [integral_add (integrable_const _) ((sum_mem S _).integrable one_le_two), sum_mean, add_zero, integral_const,
    probReal_univ, one_smul]

theorem premium_load (home i : Country) : E.premium S home i = ∑ k, load E home k * (load E home k - load E i k) := by
  have := S.independent.isProbabilityMeasure
  have squares (j : Country) : E.rate S j = E.alpha + E.chi * E.z j + E.chi * E.zWorld - (∑ k, load E j k ^ 2) / 2 := by
    simp only [Economy.rate, logDiscount_eq, sum_exp, Real.log_exp]
    ring
  rw [Economy.premium, excessReturn_mean, funext (excessReturn_eq E S home i),
    variance_const_add (sum_mem S _).aestronglyMeasurable, sum_variance, squares, squares]
  have expand : ∑ k, (load E i k - load E home k) ^ 2 + 2 * ∑ k, load E home k * load E i k
      = ∑ k, load E i k ^ 2 + ∑ k, load E home k ^ 2 := by
    rw [mul_sum, ← sum_add_distrib, ← sum_add_distrib]
    exact sum_congr rfl fun k _ => by ring
  simp only [mul_sub, sum_sub_distrib, ← sq]
  linarith

/-- **Equation (4.1).** The premium is minus the covariance of the return with the investor's discount factor:
it is the reward for a return that is low when money is worth most. -/
theorem premium_is_covariance (home i : Country) :
    E.premium S home i = -cov[E.logDiscount S home, E.excessReturn S home i; P] := by
  have := S.independent.isProbabilityMeasure
  rw [premium_load, funext (logDiscount_eq E S home), funext (excessReturn_eq E S home i),
    covariance_const_add_left ((sum_mem S _).integrable one_le_two),
    covariance_const_add_right ((sum_mem S _).integrable one_le_two), sum_covariance, ← sum_neg_distrib]
  exact sum_congr rfl fun k _ => by ring

/-- The premium of one foreign currency. The first part pays for the shock of the home country and is the
same for every currency; the second pays for world risk. Risk of the foreign country alone earns nothing. -/
theorem premium_eq {home i : Country} (foreign : i ≠ home) : E.premium S home i
    = E.gamma * E.z home + E.worldRisk home * (E.worldRisk home - E.worldRisk i) := by
  have own (j : Country) : (if j = home then -E.ownRisk home else 0)
      * ((if j = home then -E.ownRisk home else 0) - if j = i then -E.ownRisk i else 0)
      = if j = home then E.ownRisk home ^ 2 else 0 := by
    split_ifs with a b
    · exact absurd (b.symm.trans a) foreign
    all_goals ring
  simp only [premium_load, load, Fintype.sum_option, own, sum_ite_eq', mem_univ, ite_true, E.ownRisk_sq]
  ring

/-! ### The carry trade -/

variable {home : Country} {high low : Finset Country}

/-- **What the carry trade pays for.** The premium of `high` over `low` is the exposure of the home investor to the world shock, times how much
more exposed the countries in `low` are than those in `high`. The countries' own shocks and their size, `γ zⁱ`, do not appear in it. -/
theorem carry_premium (some_high : high.Nonempty) (some_low : low.Nonempty) (foreign_high : home ∉ high)
    (foreign_low : home ∉ low) : average high (E.premium S home) - average low (E.premium S home)
      = E.worldRisk home * (average low E.worldRisk - average high E.worldRisk) := by
  have basket {b : Finset Country} (some : b.Nonempty) (foreign : home ∉ b) : average b (E.premium S home)
      = E.gamma * E.z home + E.worldRisk home * (E.worldRisk home - average b E.worldRisk) := by
    have n : (#b : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr some.card_ne_zero
    simp only [average]
    rw [sum_congr rfl fun i hi => premium_eq E S (ne_of_mem_of_not_mem hi foreign)]
    simp only [sum_add_distrib, sum_const, nsmul_eq_mul, ← mul_sum, sum_sub_distrib]
    field_simp
  rw [basket some_high foreign_high, basket some_low foreign_low]
  ring

/-- **The authors' reading.** A positive premium means that the countries whose currencies are borrowed are
more exposed to the world shock. If all countries were equally exposed, the premium would be zero. -/
theorem carry_needs_world_risk (some_high : high.Nonempty) (some_low : low.Nonempty) (foreign_high : home ∉ high)
    (foreign_low : home ∉ low) (positive : 0 < average high (E.premium S home) - average low (E.premium S home)) :
    average high E.worldRisk < average low E.worldRisk := by
  rw [carry_premium E S some_high some_low foreign_high foreign_low] at positive
  exact sub_pos.mp (pos_of_mul_pos_right positive (Real.sqrt_nonneg _))

/-- **Why interest rates find these countries.** Let country `i` be at least as exposed as `j`, because of a
larger loading (a lasting difference) or a more volatile state (a passing one); neither may be smaller. If
volatility lowers interest rates, `χ ≤ (γ + κ) / 2` (Condition 4.2), then neither the rate of `i` nor the premium
of its currency is higher. -/
theorem lower_rate_lower_premium {i j : Country} (foreign_i : i ≠ home) (foreign_j : j ≠ home)
    (precaution : E.chi ≤ (E.gamma + E.kappa) / 2) (loading : E.delta j ≤ E.delta i) (state : E.z j ≤ E.z i) :
    E.rate S i ≤ E.rate S j ∧ E.premium S home i ≤ E.premium S home j := by
  have world := mul_le_mul_of_nonneg_right loading E.zWorld_nonneg
  constructor
  · rw [rate_eq, rate_eq]
    nlinarith [mul_nonneg (sub_nonneg.mpr precaution) (sub_nonneg.mpr state)]
  · rw [premium_eq E S foreign_i, premium_eq E S foreign_j]
    have exposed : E.worldRisk j ≤ E.worldRisk i :=
      Real.sqrt_le_sqrt (add_le_add world (mul_le_mul_of_nonneg_left state E.kappa_nonneg))
    have : E.worldRisk home * E.worldRisk j ≤ E.worldRisk home * E.worldRisk i :=
      mul_le_mul_of_nonneg_left exposed (Real.sqrt_nonneg _)
    linarith

/-- The surprise of the carry trade is the world shock times the
difference in exposure, plus what is left of the countries' own shocks. -/
theorem carry_surprise (some_high : high.Nonempty) (some_low : low.Nonempty) (ω : Ω) :
    E.carry S home high low ω - ∫ x, E.carry S home high low x ∂P
      = (average low E.worldRisk - average high E.worldRisk) * S.shock none ω + E.ownNoise S high low ω := by
  have := S.independent.isProbabilityMeasure
  have integrable (i : Country) : Integrable (E.excessReturn S home i) P := by
    rw [funext (excessReturn_eq E S home i)]
    exact (integrable_const _).add ((sum_mem S _).integrable one_le_two)
  have one (i : Country) : E.excessReturn S home i ω - ∫ x, E.excessReturn S home i x ∂P
      = E.ownRisk home * S.shock (some home) ω + E.worldRisk home * S.shock none ω - E.worldRisk i * S.shock none ω
        - E.ownRisk i * S.shock (some i) ω := by
    rw [excessReturn_mean]
    simp only [Economy.excessReturn, Economy.logDiscount]
    ring
  have mean (b : Finset Country) : ∫ x, average b (fun i => E.excessReturn S home i x) ∂P
      = average b fun i => ∫ x, E.excessReturn S home i x ∂P := by
    simp only [average, integral_div, integral_finsetSum _ fun i _ => integrable i]
  have basket {b : Finset Country} (some : b.Nonempty) :
      average b (fun i => E.excessReturn S home i ω) - average b (fun i => ∫ x, E.excessReturn S home i x ∂P)
        = E.ownRisk home * S.shock (Option.some home) ω + E.worldRisk home * S.shock none ω
          - average b E.worldRisk * S.shock none ω - average b fun i => E.ownRisk i * S.shock (Option.some i) ω := by
    have n : (#b : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr some.card_ne_zero
    rw [average, average, ← sub_div, ← sum_sub_distrib, sum_congr rfl fun i _ => one i]
    simp only [average, sum_sub_distrib, sum_const, nsmul_eq_mul, ← sum_mul]
    field_simp
  simp only [Economy.carry, Economy.ownNoise]
  rw [integral_sub, mean, mean]
  · linarith [basket some_high, basket some_low]
  · exact (integrable_finsetSum _ fun i _ => integrable i).div_const _
  · exact (integrable_finsetSum _ fun i _ => integrable i).div_const _

/-- The countries' own shocks average out: the variance of what is left is at most a bound that falls with the size of both baskets. The paper uses
the limit, in which it is zero. -/
theorem own_noise_vanishes (some_high : high.Nonempty) (some_low : low.Nonempty) {largest : ℝ}
    (bounded : ∀ i, E.gamma * E.z i ≤ largest) :
    Var[E.ownNoise S high low; P] ≤ largest * (1 / #low + 1 / #high) := by
  let share (b : Finset Country) (j : Country) : ℝ := if j ∈ b then E.ownRisk j / #b else 0
  let weight : Option Country → ℝ := fun k => k.elim 0 fun j => share low j - share high j
  have as_sum : E.ownNoise S high low = fun ω => ∑ k, weight k * S.shock k ω := by
    funext ω
    simp [Economy.ownNoise, average, weight, share, Fintype.sum_option, sub_mul, ite_mul, sum_sub_distrib, sum_div,
      div_mul_eq_mul_div]
  have small {b : Finset Country} (some : b.Nonempty) : ∑ j, share b j ^ 2 ≤ largest * (1 / #b) := by
    have n : (0 : ℝ) < #b := Nat.cast_pos.mpr some.card_pos
    have total : ∑ j ∈ b, E.ownRisk j ^ 2 ≤ #b * largest := by
      simpa using sum_le_sum fun j (_ : j ∈ b) => (E.ownRisk_sq j).trans_le (bounded j)
    simp only [share, ite_pow, div_pow, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true, zero_pow, sum_ite_mem, univ_inter,
      ← sum_div]
    rw [div_le_iff₀ (by positivity)]
    calc _ ≤ _ := total
      _ = _ := by field_simp
  have positive (b : Finset Country) (j : Country) : 0 ≤ share b j := by
    simp only [share]
    split_ifs
    · exact div_nonneg (Real.sqrt_nonneg _) (Nat.cast_nonneg _)
    · exact le_rfl
  rw [as_sum, sum_variance, Fintype.sum_option, mul_add]
  calc _ = ∑ j, (share low j - share high j) ^ 2 := by simp [weight]
    _ ≤ ∑ j, (share low j ^ 2 + share high j ^ 2) :=
      sum_le_sum fun j _ => by nlinarith [mul_nonneg (positive low j) (positive high j)]
    _ ≤ _ := by
      rw [sum_add_distrib]
      exact add_le_add (small some_low) (small some_high)

/-- **Proposition 4.1, for baskets of any size.** The surprise of the carry trade is the world shock, times the
difference in exposure, plus a remainder whose variance is at most a bound that falls with the size of both baskets. -/
theorem carry_is_world_shock (some_high : high.Nonempty) (some_low : low.Nonempty) {largest : ℝ}
    (bounded : ∀ i, E.gamma * E.z i ≤ largest) :
    (∀ ω, E.carry S home high low ω - ∫ x, E.carry S home high low x ∂P
      = (average low E.worldRisk - average high E.worldRisk) * S.shock none ω + E.ownNoise S high low ω)
    ∧ Var[E.ownNoise S high low; P] ≤ largest * (1 / #low + 1 / #high) :=
  ⟨carry_surprise E S some_high some_low, own_noise_vanishes E S some_high some_low bounded⟩

/-! ### The assumptions can hold together -/

/-- Independent standard normal shocks exist for any finite set of countries. -/
noncomputable def someShocks (Country : Type*) [Fintype Country] :
    Shocks (Measure.pi fun _ : Option Country => gaussianReal 0 1) Country where
  shock k ω := ω k
  normal k := (measurePreserving_eval (fun _ : Option Country => gaussianReal 0 1) k).hasLaw
  independent := iIndepFun_pi (X := fun _ x => x) fun _ => aemeasurable_id

/-- Home is country 0. Country 1 is more exposed to the world than home and country 2 not at all: 1 has the
lower interest rate, and lending in 2 while borrowing in 1 earns a premium. -/
example : ∃ E : Economy (Fin 3), E.rate (someShocks _) 1 < E.rate (someShocks _) 2 ∧
    0 < average {2} (E.premium (someShocks _) 0) - average {1} (E.premium (someShocks _) 0) := by
  refine ⟨⟨3, 0, 1, 0, ![1, 4, 0], fun _ => 1, 1, by simp, by simp, ?_, by simp, by simp⟩, ?_, ?_⟩
  · intro i; fin_cases i <;> simp
  · rw [rate_eq, rate_eq]
    norm_num
  · rw [carry_premium _ _ (by simp) (by simp) (by simp) (by simp)]
    simp [average, Economy.worldRisk]

end CurrencyCarry
