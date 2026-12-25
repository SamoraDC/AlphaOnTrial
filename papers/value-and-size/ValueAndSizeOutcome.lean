module

public import Common
public import ValueAndSize

/-!
# Fama and French (1993) after the sample: 35 years are too few

The premium of cheap companies swings so much that its average is known only roughly. The first theorem says what the paper's own assumption adds:
where one value of a dollar prices all stocks, the pay for risk sets a speed limit, and no strategy with weights fixed beforehand is expected to stand
out from luck faster. The others put our numbers into it and into the arithmetic of averages.
-/

@[expose] public section

open Common ValueAndSize MeasureTheory ProbabilityTheory

namespace ValueAndSizeOutcome

/-! ## A fair premium is slow to see -/

variable {Ω Stock Factor : Type*} [MeasurableSpace Ω] {P : Measure Ω} [Fintype Stock] [Fintype Factor] {best : ℝ} {n : ℕ}

/-- `n` months of a strategy in a market with rational prices. The market, what a dollar is worth and the weights may differ from month to month, but
the weights are numbers fixed beforehand. For a strategy that follows a ranking, `Stock` is a place in it, such as the tenth cheapest company. -/
structure FairMonths (P : Measure Ω) (Stock Factor : Type*) [Fintype Stock] [Fintype Factor] (best : ℝ) (n : ℕ) where
  market : Fin n → Market P Stock Factor
  worth : Fin n → Ω → ℝ
  weight : Fin n → Stock → ℝ
  /-- In every month one value of a dollar prices all stocks, bought or sold short, without costs. This is the assumption of the paper that is
  on trial. -/
  rational : ∀ t, (market t).Rational (worth t)
  /-- In no month can fair prices pay more for risk: `best` is a ceiling for the square of the monthly return per unit of risk that the value of a
  dollar allows. Nobody can observe it, and the stocks may offer less. -/
  pay : ∀ t, bestReward P (worth t) ≤ best
  /-- The returns of two months are not correlated. Real months break this a little: good and bad ones come in runs. -/
  unrelated : ∀ s t, s ≠ t → cov[fun ω => ∑ i, weight s i * (market s).excess i ω, fun ω => ∑ i, weight t i * (market t).excess i ω; P] = 0

namespace FairMonths

/-- Return of the strategy in month `t` above the Treasury bill. -/
def gain (plan : FairMonths P Stock Factor best n) (t : Fin n) (ω : Ω) : ℝ := ∑ i, plan.weight t i * (plan.market t).excess i ω

/-- The t-value to expect: the expected average return over the months, divided by the standard deviation of that average. -/
noncomputable def standsOut (plan : FairMonths P Stock Factor best n) : ℝ :=
  (∫ ω, (∑ t, plan.gain t ω) / (n : ℝ) ∂P) / √Var[fun ω => (∑ t, plan.gain t ω) / (n : ℝ); P]

end FairMonths

/-- **A fair premium is slow to see.** If one value of a dollar prices all stocks, no strategy, of however many stocks and with whatever weights fixed
beforehand, is expected to reach the t-value `z` before `z ^ 2 / best` months. If a strategy is expected to stand out sooner, one of the assumptions
is wrong: no single value of a dollar prices what it trades, costs are missing, the value of a dollar swings more than `best` allows, or the months
are related. The theorem speaks of what is expected: luck, or a search among many strategies, can show a large t-value at any time. -/
theorem fair_premium_is_slow_to_see [IsProbabilityMeasure P] (plan : FairMonths P Stock Factor best n) {z : ℝ} (positive : 0 < z)
    (clear : z ≤ plan.standsOut) : z ^ 2 ≤ n * best := by
  have part (t : Fin n) (i : Stock) : MemLp (fun ω => plan.weight t i * (plan.market t).excess i ω) 2 P :=
    (excess_mem (plan.market t) i).const_mul _
  have mem (t : Fin n) : MemLp (plan.gain t) 2 P := memLp_finsetSum _ fun i _ => part t i
  have nothing (t : Fin n) : ∫ ω, plan.worth t ω * plan.gain t ω ∂P = 0 := by
    have shape : (fun ω => plan.worth t ω * plan.gain t ω)
        = fun ω => ∑ i, plan.weight t i * (plan.worth t ω * (plan.market t).excess i ω) := by
      funext ω
      rw [FairMonths.gain, Finset.mul_sum]
      exact Finset.sum_congr rfl fun i _ => by ring
    have product (i : Stock) : Integrable (fun ω => plan.weight t i * (plan.worth t ω * (plan.market t).excess i ω)) P :=
      ((plan.rational t).mem.integrable_mul (excess_mem (plan.market t) i)).const_mul _
    rw [shape, integral_finsetSum _ fun i _ => product i]
    simp [integral_const_mul, (plan.rational t).worth_nothing]
  -- month by month the squared expected return is at most `best` times the variance
  have month (t : Fin n) : P[plan.gain t] ^ 2 ≤ best * Var[plan.gain t; P] :=
    (no_position_beats_bestReward (plan.rational t).mem (plan.rational t).positive (mem t) (nothing t)).trans
      (mul_le_mul_of_nonneg_right (plan.pay t) (variance_nonneg _ _))
  -- variances of unrelated months add up
  have risk : Var[∑ t, plan.gain t; P] = ∑ t, Var[plan.gain t; P] := by
    rw [variance_sum mem]
    refine Finset.sum_congr rfl fun t _ => ?_
    rw [Finset.sum_eq_single_of_mem t (Finset.mem_univ t) fun s _ other => ?_, covariance_self (mem t).aemeasurable]
    exact plan.unrelated t s other.symm
  have mean : ∫ ω, (∑ t, plan.gain t ω) / (n : ℝ) ∂P = (∑ t, P[plan.gain t]) / n := by
    rw [integral_div, integral_finsetSum _ fun t _ => (mem t).integrable one_le_two]
  have spread : Var[fun ω => (∑ t, plan.gain t ω) / (n : ℝ); P] = (∑ t, Var[plan.gain t; P]) / n ^ 2 := by
    have shape : (fun ω => (∑ t, plan.gain t ω) / (n : ℝ)) = fun ω => (n : ℝ)⁻¹ * (∑ t, plan.gain t) ω := by
      funext ω; simp [div_eq_inv_mul]
    rw [shape, variance_const_mul, risk, inv_pow, inv_mul_eq_div]
  have bound : ((∑ t, P[plan.gain t]) / (n : ℝ)) ^ 2 ≤ n * best * ((∑ t, Var[plan.gain t; P]) / (n : ℝ) ^ 2) := by
    have cauchy : (∑ t, P[plan.gain t]) ^ 2 ≤ (n : ℝ) * ∑ t, P[plan.gain t] ^ 2 := by
      simpa using Finset.sum_mul_sq_le_sq_mul_sq Finset.univ (fun _ => (1 : ℝ)) fun t => P[plan.gain t]
    have total : ∑ t, P[plan.gain t] ^ 2 ≤ best * ∑ t, Var[plan.gain t; P] := by
      rw [Finset.mul_sum]
      exact Finset.sum_le_sum fun t _ => month t
    rw [div_pow, mul_div_assoc']
    gcongr
    nlinarith [mul_le_mul_of_nonneg_left total (Nat.cast_nonneg (α := ℝ) n)]
  rw [FairMonths.standsOut, mean, spread] at clear
  set V := (∑ t, Var[plan.gain t; P]) / (n : ℝ) ^ 2
  have some_risk : 0 < √V := by
    refine (Real.sqrt_nonneg V).lt_of_ne fun none => ?_
    rw [← none, div_zero] at clear
    linarith
  have V_pos := Real.sqrt_pos.1 some_risk
  have := pow_le_pow_left₀ (by positivity) ((le_div_iff₀ some_risk).1 clear) 2
  rw [mul_pow, Real.sq_sqrt V_pos.le] at this
  exact le_of_mul_le_mul_right (this.trans bound) V_pos

/-- The assumptions can hold together, and the bound cannot be lowered: with one fair coin per month, a stock that earns 1/2 plus or minus 1
reaches it exactly. -/
example : ∃ plan : FairMonths fair Unit Unit (1 / 4) 2, 0 < plan.standsOut ∧ plan.standsOut ^ 2 = 2 * (1 / 4) := by
  let coin (t : Fin 2) (ω : Coins) : ℝ := side (if t = 0 then ω.1 else ω.2.1)
  let market (t : Fin 2) : Market fair Unit Unit :=
    { premium := fun _ => 1 / 2
      slope := fun _ _ => 1
      shock := fun _ => coin t
      news := fun _ _ => 0
      shock_mem := fun _ => .of_discrete
      news_mem := fun _ => .of_discrete
      shock_mean := fun _ => by fin_cases t <;> norm_num [coin, average_of_coins, Fintype.sum_prod_type, side]
      news_mean := fun _ => by simp }
  let plan : FairMonths fair Unit Unit (1 / 4) 2 :=
    { market := market
      worth := fun t ω => 1 - coin t ω / 2
      weight := fun _ _ => 1
      rational := fun t => ⟨.of_discrete, by fin_cases t <;> norm_num [coin, average_of_coins, Fintype.sum_prod_type, side],
        fun _ => by
          fin_cases t <;> norm_num [market, coin, average_of_coins, Fintype.sum_prod_type, side, Market.excess, Market.surprise]⟩
      pay := fun t => by
        rw [bestReward, variance_eq_integral (measurable_of_finite _).aemeasurable]
        fin_cases t <;> norm_num [coin, average_of_coins, Fintype.sum_prod_type, side]
      unrelated := fun s t other => by
        rw [covariance_eq_sub .of_discrete .of_discrete]
        fin_cases s <;> fin_cases t <;>
          first
          | exact absurd rfl other
          | norm_num [market, coin, average_of_coins, Fintype.sum_prod_type, side, Market.excess, Market.surprise] }
  have value : plan.standsOut = 1 / 2 / √(1 / 2) := by
    rw [FairMonths.standsOut, variance_eq_integral (measurable_of_finite _).aemeasurable]
    norm_num [plan, FairMonths.gain, market, coin, average_of_coins, Fintype.sum_prod_type, side, Market.excess, Market.surprise]
  refine ⟨plan, ?_, ?_⟩ <;> rw [value]
  · positivity
  · rw [div_pow, Real.sq_sqrt (by norm_num)]
    norm_num

/-! ## The numbers -/

-- measured: value.after_sample.n
/-- Months since the end of the sample. -/
noncomputable def months : ℝ := 418
-- measured: value.after_sample.t
noncomputable def t : ℝ := 1.04303
-- measured: value.after_sample.std_error
/-- Standard error of the later average, percent per month. -/
noncomputable def error : ℝ := 0.223655
-- measured: value.in_sample.estimate
/-- The premium of the sample, percent per month. -/
noncomputable def premium : ℝ := 0.377222

-- measured: value.in_sample.n
/-- Months of the paper's sample. -/
noncomputable def sampleMonths : ℝ := 342
-- measured: value.in_sample.t
noncomputable def sampleT : ℝ := 2.38189

/-- **What fair prices would have to allow.** `√(12 * best)` is the ceiling for a yearly return per unit of risk (Sharpe ratio), twelve
uncorrelated months taken together. Only if it is above 0.33 can a fair strategy be expected to stand out from luck in the 418 months after
the sample, and only if it is above 0.44 can one be expected to reach the t-value that value had in the 342 months of the sample. -/
theorem fair_pay_needed [IsProbabilityMeasure P] (plan : FairMonths P Stock Factor best n) :
    ((n : ℝ) = months → 2 ≤ plan.standsOut → 0.33 < √(12 * best))
      ∧ ((n : ℝ) = sampleMonths → sampleT ≤ plan.standsOut → 0.44 < √(12 * best)) := by
  constructor <;> intro time clear
  · have := fair_premium_is_slow_to_see plan two_pos clear
    rw [time, months] at this
    exact Real.lt_sqrt_of_sq_lt (by linarith)
  · have := fair_premium_is_slow_to_see plan (by norm_num [sampleT]) clear
    rw [time, sampleMonths, sampleT] at this
    exact Real.lt_sqrt_of_sq_lt (by linarith)

/-- Without any assumption about prices: if the premium is what the later months show, and swings as they do, it takes more than 1530 months, 127
years, before it is expected to reach a t-value of two. `σ` is the swing of a month that belongs to the measured t-value, which already allows for
good and bad months that come in runs. -/
theorem more_than_a_century {mean σ m : ℝ} (positive : 0 < mean) (noise : 0 < σ) (time : 0 ≤ m)
    (seen : expectedT mean σ months = t) (clear : 2 ≤ expectedT mean σ m) : 1530 < m := by
  have := (observations_needed (n := months) positive noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, t]

/-- Even if nothing had been lost, the later months would not be expected to show it: the whole premium of the sample would
come to a t-value of 1.7. -/
theorem the_whole_premium_would_not_show {σ : ℝ} (noise : σ / √months = error) : expectedT premium σ months < 1.7 := by
  rw [expectedT, noise]
  norm_num [premium, error]

end ValueAndSizeOutcome
