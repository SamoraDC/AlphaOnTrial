module

public import Mathlib.Probability.Moments.Variance
public import Mathlib.Probability.UniformOn

/-!
# Frazzini and Pedersen (2014): why the bet against beta pays, and who pays it

One period of the model in Section 2. Every investor holds the portfolio that they like best among those their borrowing limit allows, and together
they hold all shares. The Lagrange multipliers `ψ` of the paper are derived from this, not assumed.

* `security_market_line` (Proposition 1): the expected return is `r_f + ψ + β λ`, with a slope `λ` above zero that is smaller than that of the CAPM
  exactly when the limit keeps some investor from a portfolio that they would prefer.
* `bab_pays_iff_a_limit_binds` (Proposition 2): the factor earns `ψ (β_H - β_L) / (β_L β_H)`, which is above zero exactly when the limit keeps some
  investor from a portfolio that they would prefer.
* `who_pays`: over all investors alphas add up to zero. They are negative for those whose limit binds more than
  average and positive for those whose limit binds less.
* `tight_limit_means_high_beta` (first part of Proposition 5): those who pay hold a portfolio with a beta above one.
* `assumptions_are_possible`: an economy with two investors and two securities satisfies every assumption.

Assumed, although real markets violate it: all investors have the same, correct beliefs about payoffs (`P` is one measure for all), they lend and
borrow at one riskless rate, they like nothing but mean and variance, there is one period, and trading is free.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace BettingAgainstBeta

variable {Ω Investor Security : Type*} [MeasurableSpace Ω] [Fintype Investor] [Fintype Security]

/-- The securities for one period: what a share is worth tomorrow with its dividend, `P_{t+1} + δ_{t+1}`,
its price today, and the riskless rate. A portfolio `x` holds `x s` shares of security `s`. -/
structure Securities (P : Measure Ω) (Security : Type*) where
  payoff : Security → Ω → ℝ
  price : Security → ℝ
  riskless : ℝ
  payoff_mem : ∀ s, MemLp (payoff s) 2 P

namespace Securities

variable {P : Measure Ω} (S : Securities P Security) (x y z : Security → ℝ) (c : ℝ)

/-- What the portfolio costs today. -/
def cost : ℝ := ∑ s, x s * S.price s

/-- What the portfolio is worth tomorrow. -/
def payout (ω : Ω) : ℝ := ∑ s, x s * S.payoff s ω

/-- Its return. -/
noncomputable def ret (ω : Ω) : ℝ := S.payout x ω / S.cost x - 1

/-- Expected gain over the riskless asset, `x' (E (P + δ) - (1 + r_f) P)`. -/
noncomputable def reward : ℝ := ∫ ω, S.payout x ω ∂P - (1 + S.riskless) * S.cost x

/-- Covariance of two portfolios, `x' Ω y`. -/
noncomputable def covar : ℝ := cov[S.payout x, S.payout y; P]

/-- The objective (1) of an investor with risk aversion `γ`. -/
noncomputable def utility (γ : ℝ) (x : Security → ℝ) : ℝ := S.reward x - γ / 2 * S.covar x x

theorem payout_mem : MemLp (S.payout x) 2 P := memLp_finsetSum _ fun s _ => (S.payoff_mem s).const_mul (x s)

theorem cost_add : S.cost (x + y) = S.cost x + S.cost y := by simp [cost, add_mul, sum_add_distrib]

theorem cost_smul : S.cost (c • x) = c * S.cost x := by simp [cost, mul_sum, mul_assoc]

theorem payout_add : S.payout (x + y) = S.payout x + S.payout y := by
  funext ω; simp [payout, add_mul, sum_add_distrib]

theorem payout_smul : S.payout (c • x) = c • S.payout x := by
  funext ω; simp [payout, mul_sum, mul_assoc]

theorem reward_smul : S.reward (c • x) = c * S.reward x := by
  simp only [reward, payout_smul, cost_smul, Pi.smul_apply, smul_eq_mul, integral_const_mul]
  ring

theorem covar_comm : S.covar x y = S.covar y x := covariance_comm _ _

theorem covar_smul_left : S.covar (c • x) z = c * S.covar x z := by
  rw [covar, payout_smul, covariance_smul_left]; rfl

theorem covar_smul_right : S.covar z (c • x) = c * S.covar z x := by
  rw [covar_comm, covar_smul_left, covar_comm]

theorem covar_self_nonneg : 0 ≤ S.covar x x := by
  rw [covar, covariance_self (S.payout_mem x).aestronglyMeasurable.aemeasurable]
  exact variance_nonneg _ _

variable [IsProbabilityMeasure P]

theorem reward_add : S.reward (x + y) = S.reward x + S.reward y := by
  have h (x) : Integrable (S.payout x) P := (S.payout_mem x).integrable one_le_two
  simp only [reward, payout_add, cost_add, Pi.add_apply]
  rw [integral_add (h x) (h y)]
  ring

theorem covar_add_left : S.covar (x + y) z = S.covar x z + S.covar y z := by
  rw [covar, payout_add, covariance_add_left (S.payout_mem x) (S.payout_mem y) (S.payout_mem z)]; rfl

theorem covar_add_right : S.covar z (x + y) = S.covar z x + S.covar z y := by
  rw [covar_comm, covar_add_left, covar_comm S x, covar_comm S y]

theorem covar_step : S.covar (x + c • y) (x + c • y) = S.covar x x + 2 * c * S.covar y x + c ^ 2 * S.covar y y := by
  rw [covar_add_left, covar_add_right, covar_add_right, covar_smul_left, covar_smul_left, covar_smul_right,
    covar_smul_right, covar_comm S x y]
  ring

/-- A portfolio without risk moves with nothing. -/
theorem covar_eq_zero (riskfree : S.covar x x = 0) : S.covar y x = 0 := by
  by_contra n
  have positive := S.covar_self_nonneg (y + (-(S.covar y y + 1) / (2 * S.covar y x)) • x)
  have cancel : 2 * (-(S.covar y y + 1) / (2 * S.covar y x)) * S.covar y x = -(S.covar y y + 1) := by field_simp
  rw [covar_step, riskfree, covar_comm S x y, cancel] at positive
  linarith

theorem utility_step (γ t : ℝ) : S.utility γ (x + t • y)
    = S.utility γ x + t * (S.reward y - γ * S.covar y x) - γ / 2 * t ^ 2 * S.covar y y := by
  rw [utility, utility, reward_add, reward_smul, covar_step]
  ring

/-- If no affordable portfolio is better than `x`, a small step in a direction `y` that costs nothing does not help. -/
theorem no_better_direction {γ m w : ℝ} (affordable : m * S.cost x ≤ w)
    (best : ∀ y, m * S.cost y ≤ w → S.utility γ y ≤ S.utility γ x) (free : m * S.cost y ≤ 0) :
    S.reward y - γ * S.covar y x ≤ 0 := by
  by_contra! gain
  have step (t : ℝ) (t_pos : 0 < t) : S.reward y - γ * S.covar y x ≤ γ / 2 * S.covar y y * t := by
    have := best (x + t • y) (by rw [cost_add, cost_smul]; nlinarith)
    rw [utility_step] at this
    nlinarith
  have curved : 0 < γ / 2 * S.covar y y := by linarith [step 1 one_pos]
  have := step _ (div_pos gain (mul_pos two_pos curved))
  rw [mul_div_assoc', mul_comm (γ / 2 * S.covar y y), mul_div_mul_right _ _ curved.ne'] at this
  linarith

end Securities

/-- A competitive equilibrium in which borrowing is limited. -/
structure Equilibrium {P : Measure Ω} (S : Securities P Security) (Investor : Type*) [Fintype Investor] where
  /-- Shares outstanding, `x*`: the market portfolio. -/
  supply : Security → ℝ
  /-- Risk aversion `γ^i`. -/
  aversion : Investor → ℝ
  /-- `m^i`: 1 forbids borrowing, more than 1 also keeps some wealth in cash, 1/2 lets one dollar buy two. -/
  margin : Investor → ℝ
  /-- Wealth `W^i`. -/
  wealth : Investor → ℝ
  /-- Portfolio `x^i`. -/
  holding : Investor → Security → ℝ
  aversion_pos : ∀ i, 0 < aversion i
  margin_nonneg : ∀ i, 0 ≤ margin i
  /-- The limit (2). -/
  affordable : ∀ i, margin i * S.cost (holding i) ≤ wealth i
  /-- Each investor has the best portfolio that they can afford. -/
  best : ∀ i x, margin i * S.cost x ≤ wealth i → S.utility (aversion i) x ≤ S.utility (aversion i) (holding i)
  /-- Demand equals supply (3). -/
  clearing : ∑ i, holding i = supply
  /-- The market is worth something and is risky, so that its return and the betas exist. -/
  value_pos : 0 < S.cost supply
  risk_pos : 0 < S.covar supply supply

namespace Equilibrium

variable {P : Measure Ω} {S : Securities P Security} (E : Equilibrium S Investor)

/-- The limit keeps investor `i` from a portfolio that they would prefer. -/
def LimitBinds (i : Investor) : Prop := ∃ x, S.utility (E.aversion i) (E.holding i) < S.utility (E.aversion i) x

/-- Sum of the risk tolerances, `1 / γ`. -/
noncomputable def tolerance : ℝ := ∑ i, 1 / E.aversion i

theorem tolerance_pos : 0 < E.tolerance := by
  refine sum_pos (fun i _ => one_div_pos.mpr (E.aversion_pos i)) (ne_empty_iff_nonempty.mp fun none => ?_)
  have := E.value_pos
  rw [← E.clearing, none, sum_empty] at this
  simp [Securities.cost] at this

/-- Beta of a portfolio, `cov (r, r_M) / var r_M`. -/
noncomputable def beta (x : Security → ℝ) : ℝ := cov[S.ret x, S.ret E.supply; P] / Var[S.ret E.supply; P]

/-- Expected gain in dollars that the exposure to the market does not explain: alpha times the money invested. -/
noncomputable def alpha (x : Security → ℝ) : ℝ :=
  S.reward x - S.covar x E.supply / S.covar E.supply E.supply * S.reward E.supply

/-- The betting-against-beta factor (9): low-beta stocks leveraged to a beta of one, minus high-beta stocks
scaled down to a beta of one. -/
noncomputable def bab (low high : Security → ℝ) (ω : Ω) : ℝ :=
  (S.ret low ω - S.riskless) / E.beta low - (S.ret high ω - S.riskless) / E.beta high

variable [IsProbabilityMeasure P]

/-- Equation (4) for any portfolio `x`: at the best affordable choice, room under the limit has a price `ψ`. -/
theorem exists_multiplier (i : Investor) : ∃ ψ, 0 ≤ ψ ∧
    ∀ x, S.reward x - E.aversion i * S.covar x (E.holding i) = ψ * S.cost x := by
  have slope (x) (h : S.cost x ≤ 0) : S.reward x - E.aversion i * S.covar x (E.holding i) ≤ 0 :=
    S.no_better_direction _ _ (E.affordable i) (E.best i) (mul_nonpos_of_nonneg_of_nonpos (E.margin_nonneg i) h)
  have value := E.value_pos
  refine ⟨(S.reward E.supply - E.aversion i * S.covar E.supply (E.holding i)) / S.cost E.supply, ?_, fun x => ?_⟩
  · have := slope ((-1 : ℝ) • E.supply) (by rw [S.cost_smul]; linarith)
    rw [S.reward_smul, S.covar_smul_left] at this
    exact div_nonneg (by linarith) value.le
  · have up := slope (x + (-(S.cost x / S.cost E.supply)) • E.supply) (by
      rw [S.cost_add, S.cost_smul]; field_simp; linarith)
    have down := slope ((-1 : ℝ) • (x + (-(S.cost x / S.cost E.supply)) • E.supply)) (by
      rw [S.cost_smul, S.cost_add, S.cost_smul]; field_simp; linarith)
    rw [S.reward_smul, S.covar_smul_left] at down
    rw [S.reward_add, S.covar_add_left, S.reward_smul, S.covar_smul_left] at up down
    rw [div_mul_eq_mul_div, mul_div_assoc, mul_comm]
    linarith

/-- The Lagrange multiplier `ψ^i`. -/
noncomputable def multiplier (i : Investor) : ℝ := (E.exists_multiplier i).choose

theorem multiplier_nonneg (i : Investor) : 0 ≤ E.multiplier i := (E.exists_multiplier i).choose_spec.1

theorem best_choice (i : Investor) (x : Security → ℝ) :
    S.reward x - E.aversion i * S.covar x (E.holding i) = E.multiplier i * S.cost x :=
  (E.exists_multiplier i).choose_spec.2 x

theorem multiplier_pos_iff (i : Investor) : 0 < E.multiplier i ↔ E.LimitBinds i := by
  constructor
  · intro positive
    by_contra none
    simp only [LimitBinds, not_exists, not_lt] at none
    have := S.no_better_direction (m := 0) (w := 0) (E.holding i) E.supply (by simp) (fun y _ => none y) (by simp)
    rw [best_choice] at this
    exact absurd this (not_le.mpr (mul_pos positive E.value_pos))
  · rintro ⟨x, better⟩
    refine (E.multiplier_nonneg i).lt_of_ne fun zero => ?_
    have step := S.utility_step (E.holding i) (x + (-1 : ℝ) • E.holding i) (E.aversion i) 1
    have same : E.holding i + (1 : ℝ) • (x + (-1 : ℝ) • E.holding i) = x := by simp
    rw [best_choice, ← zero, same] at step
    have := mul_nonneg (E.aversion_pos i).le (S.covar_self_nonneg (x + (-1 : ℝ) • E.holding i))
    linarith

/-- How tight the limits are, `ψ`: the average multiplier, weighted by risk tolerance. -/
noncomputable def tightness : ℝ := (∑ i, E.multiplier i / E.aversion i) / E.tolerance

theorem tightness_nonneg : 0 ≤ E.tightness :=
  div_nonneg (sum_nonneg fun i _ => div_nonneg (E.multiplier_nonneg i) (E.aversion_pos i).le) E.tolerance_pos.le

theorem tightness_pos_iff : 0 < E.tightness ↔ ∃ i, E.LimitBinds i := by
  have each (i : Investor) : 0 ≤ E.multiplier i / E.aversion i :=
    div_nonneg (E.multiplier_nonneg i) (E.aversion_pos i).le
  rw [tightness, div_pos_iff_of_pos_right E.tolerance_pos, sum_pos_iff_of_nonneg fun i _ => each i]
  simp only [mem_univ, true_and, ← multiplier_pos_iff, div_pos_iff_of_pos_right (E.aversion_pos _)]

/-- Equation (6) for any portfolio `x`: the sum of (4) over all investors. -/
theorem market_choice (x : Security → ℝ) :
    S.reward x = S.covar x E.supply / E.tolerance + E.tightness * S.cost x := by
  have total := E.tolerance_pos
  have held : S.covar x E.supply = ∑ i, S.covar x (E.holding i) := by
    rw [← E.clearing]
    exact map_sum (AddMonoidHom.mk' (fun y => S.covar x y) fun a b => S.covar_add_right a b x) _ _
  have each : ∑ i, (S.reward x * (1 / E.aversion i) - S.covar x (E.holding i))
      = ∑ i, E.multiplier i / E.aversion i * S.cost x := by
    refine sum_congr rfl fun i _ => ?_
    have := E.best_choice i x
    have := E.aversion_pos i
    field_simp
    linarith
  rw [sum_sub_distrib, ← mul_sum, ← sum_mul, ← held, ← tolerance] at each
  rw [tightness]
  field_simp
  linarith

theorem covariance_ret (x y : Security → ℝ) : cov[S.ret x, S.ret y; P] = S.covar x y / (S.cost x * S.cost y) := by
  have h (x) : Integrable (fun ω => S.payout x ω / S.cost x) P := ((S.payout_mem x).integrable one_le_two).div_const _
  have e (x) : S.ret x = fun ω => S.payout x ω / S.cost x - 1 := rfl
  rw [e x, e y, covariance_sub_const_left (h x), covariance_sub_const_right (h y), covariance_fun_div_left,
    covariance_fun_div_right, div_div, mul_comm]
  rfl

theorem beta_mul_cost {x : Security → ℝ} (priced : S.cost x ≠ 0) :
    E.beta x * S.cost x = S.covar x E.supply / S.covar E.supply E.supply * S.cost E.supply := by
  have measurable : AEMeasurable (S.ret E.supply) P :=
    (((S.payout_mem _).aestronglyMeasurable.aemeasurable).div_const _).sub_const _
  have := E.value_pos.ne'
  have := E.risk_pos.ne'
  rw [beta, ← covariance_self measurable, covariance_ret, covariance_ret]
  field_simp

theorem mean_ret {x : Security → ℝ} (priced : S.cost x ≠ 0) :
    ∫ ω, S.ret x ω ∂P = S.riskless + S.reward x / S.cost x := by
  have e : S.ret x = fun ω => S.payout x ω / S.cost x - 1 := rfl
  rw [e, integral_sub (((S.payout_mem x).integrable one_le_two).div_const _) (integrable_const _), integral_div,
    Securities.reward]
  simp only [integral_const, probReal_univ, one_smul]
  field_simp
  ring

/-- The expected return of every security and portfolio is `r_f + ψ + β λ` with `λ = E r_M - r_f - ψ`. -/
theorem expected_ret {x : Security → ℝ} (priced : S.cost x ≠ 0) :
    ∫ ω, S.ret x ω ∂P = S.riskless + E.tightness
      + E.beta x * (∫ ω, S.ret E.supply ω ∂P - S.riskless - E.tightness) := by
  have value := E.value_pos.ne'
  have risk := E.risk_pos.ne'
  have total := E.tolerance_pos.ne'
  have slope : E.beta x = S.covar x E.supply / S.covar E.supply E.supply * S.cost E.supply / S.cost x :=
    eq_div_of_mul_eq priced (E.beta_mul_cost priced)
  rw [mean_ret priced, mean_ret value, E.market_choice x, E.market_choice E.supply, slope]
  field_simp
  ring

/-- **Proposition 1.** The expected return of every security and portfolio is `r_f + ψ + β λ` with `λ = E r_M - r_f - ψ`. The
slope `λ` is always above zero. It is smaller than the slope of the CAPM, `E r_M - r_f`, exactly when a limit binds. -/
theorem security_market_line {x : Security → ℝ} (priced : S.cost x ≠ 0) :
    ∫ ω, S.ret x ω ∂P = S.riskless + E.tightness
        + E.beta x * (∫ ω, S.ret E.supply ω ∂P - S.riskless - E.tightness)
      ∧ 0 < ∫ ω, S.ret E.supply ω ∂P - S.riskless - E.tightness
      ∧ (∫ ω, S.ret E.supply ω ∂P - S.riskless - E.tightness < ∫ ω, S.ret E.supply ω ∂P - S.riskless
        ↔ ∃ i, E.LimitBinds i) := by
  refine ⟨E.expected_ret priced, ?_, by rw [sub_lt_self_iff, tightness_pos_iff]⟩
  have value := E.value_pos.ne'
  have slope : ∫ ω, S.ret E.supply ω ∂P - S.riskless - E.tightness
      = S.covar E.supply E.supply / E.tolerance / S.cost E.supply := by
    rw [mean_ret value, E.market_choice E.supply]
    field_simp
    ring
  rw [slope]
  exact div_pos (div_pos E.risk_pos E.tolerance_pos) E.value_pos

/-- **Proposition 1, second part.** Alpha is `ψ (1 - β)` per dollar: it falls with beta. -/
theorem alpha_eq {x : Security → ℝ} (priced : S.cost x ≠ 0) :
    E.alpha x = E.tightness * (S.cost x * (1 - E.beta x)) := by
  have risk := E.risk_pos.ne'
  have total := E.tolerance_pos.ne'
  rw [mul_sub, mul_one, mul_comm (S.cost x) (E.beta x), E.beta_mul_cost priced, alpha, E.market_choice x,
    E.market_choice E.supply]
  field_simp
  ring

variable {low high : Security → ℝ}

/-- **Proposition 2.** The factor earns `ψ` times the spread between the betas of its two sides. -/
theorem expected_bab (low_priced : S.cost low ≠ 0) (high_priced : S.cost high ≠ 0) (low_pos : 0 < E.beta low)
    (high_pos : 0 < E.beta high) :
    ∫ ω, E.bab low high ω ∂P = (E.beta high - E.beta low) / (E.beta low * E.beta high) * E.tightness := by
  have h (x) : Integrable (S.ret x) P :=
    (((S.payout_mem x).integrable one_le_two).div_const _).sub (integrable_const _)
  have side_integrable (x) : Integrable (fun ω => (S.ret x ω - S.riskless) / E.beta x) P :=
    ((h x).sub (integrable_const _)).div_const _
  have side (x) :
      ∫ ω, (S.ret x ω - S.riskless) / E.beta x ∂P = (∫ ω, S.ret x ω ∂P - S.riskless) / E.beta x := by
    rw [integral_div, integral_sub (h x) (integrable_const _)]
    simp
  simp only [bab]
  rw [integral_sub (side_integrable low) (side_integrable high), side, side, E.expected_ret low_priced,
    E.expected_ret high_priced]
  field_simp
  ring

/-- **Proposition 2 without multipliers.** The bet against beta never loses on average, and it pays exactly when a borrowing limit keeps some
investor from a portfolio that they would prefer. -/
theorem bab_pays_iff_a_limit_binds (low_priced : S.cost low ≠ 0) (high_priced : S.cost high ≠ 0)
    (low_pos : 0 < E.beta low) (spread : E.beta low < E.beta high) :
    0 ≤ ∫ ω, E.bab low high ω ∂P ∧ (0 < ∫ ω, E.bab low high ω ∂P ↔ ∃ i, E.LimitBinds i) := by
  have high_pos := low_pos.trans spread
  have size : 0 < (E.beta high - E.beta low) / (E.beta low * E.beta high) :=
    div_pos (sub_pos.mpr spread) (mul_pos low_pos high_pos)
  rw [E.expected_bab low_priced high_priced low_pos high_pos, ← tightness_pos_iff]
  exact ⟨mul_nonneg size.le E.tightness_nonneg, mul_pos_iff_of_pos_left size⟩

/-- The alpha of an investor has the sign of `ψ - ψ^i`. The factor `v` is the variance of what they hold apart from the market; it can vanish only if
all betas are one. -/
theorem gap_mul_alpha (i : Investor) : ∃ v, 0 ≤ v
    ∧ E.aversion i * ((E.tightness - E.multiplier i) * E.alpha (E.holding i)) = E.tightness * v
    ∧ (v = 0 → E.multiplier i ≠ E.tightness → ∀ x, S.cost x ≠ 0 → E.beta x = 1) := by
  have risk := E.risk_pos.ne'
  have total := E.tolerance_pos.ne'
  have gap (x) : E.aversion i * S.covar x (E.holding i) - S.covar x E.supply / E.tolerance
      = (E.tightness - E.multiplier i) * S.cost x := by
    linarith [E.best_choice i x, E.market_choice x]
  set k := E.aversion i * (S.covar (E.holding i) E.supply / S.covar E.supply E.supply) with hk
  set rest := E.aversion i • E.holding i + (-k) • E.supply with hrest
  have neutral : S.covar rest E.supply = 0 := by
    rw [hrest, S.covar_add_left, S.covar_smul_left, S.covar_smul_left, hk]
    field_simp
    ring
  have with_rest (x) : S.covar x rest = E.aversion i * S.covar x (E.holding i) - k * S.covar x E.supply := by
    rw [hrest, S.covar_add_right, S.covar_smul_right, S.covar_smul_right]
    ring
  have size : S.covar rest rest = (E.tightness - E.multiplier i) * S.cost rest := by
    have := gap rest
    rw [neutral, zero_div, sub_zero] at this
    rw [with_rest, neutral, mul_zero, sub_zero, this]
  refine ⟨S.covar rest rest, S.covar_self_nonneg rest, ?_, fun zero differ x priced => ?_⟩
  · rw [size, hrest, S.cost_add, S.cost_smul, S.cost_smul, hk, alpha, E.market_choice (E.holding i),
      E.market_choice E.supply]
    field_simp
    ring
  · have line (y) : (k - 1 / E.tolerance) * S.covar y E.supply = (E.tightness - E.multiplier i) * S.cost y := by
      rw [← gap y]
      linear_combination with_rest y - S.covar_eq_zero rest y zero
    have open_gap : E.tightness - E.multiplier i ≠ 0 := sub_ne_zero.mpr differ.symm
    have slope : k - 1 / E.tolerance ≠ 0 := fun z => by
      have := line E.supply
      rw [z, zero_mul] at this
      exact mul_ne_zero open_gap E.value_pos.ne' this.symm
    have proportional : S.covar x E.supply * S.cost E.supply = S.cost x * S.covar E.supply E.supply := by
      apply mul_left_cancel₀ (mul_ne_zero slope open_gap)
      linear_combination (E.tightness - E.multiplier i) * S.cost E.supply * line x
        - (E.tightness - E.multiplier i) * S.cost x * line E.supply
    refine mul_right_cancel₀ priced ?_
    rw [E.beta_mul_cost priced, one_mul, div_mul_eq_mul_div, proportional, mul_div_assoc, div_self risk, mul_one]

/-- **Who pays.** Over all investors alphas add up to zero, in dollars. As soon as betas differ, an investor whose
limit binds more than average has a negative alpha, and one whose limit binds less has a positive one. -/
theorem who_pays (low_priced : S.cost low ≠ 0) (high_priced : S.cost high ≠ 0) (spread : E.beta low < E.beta high) :
    ∑ i, E.alpha (E.holding i) = 0 ∧ ∀ i, (E.tightness < E.multiplier i → E.alpha (E.holding i) < 0)
      ∧ (E.multiplier i < E.tightness → 0 < E.alpha (E.holding i)) := by
  constructor
  · have add (x y) : E.alpha (x + y) = E.alpha x + E.alpha y := by
      simp only [alpha, S.reward_add, S.covar_add_left]
      ring
    have total : E.alpha (∑ i, E.holding i) = ∑ i, E.alpha (E.holding i) :=
      map_sum (AddMonoidHom.mk' E.alpha add) _ _
    rw [← total, E.clearing, alpha, div_self E.risk_pos.ne', one_mul, sub_self]
  · intro i
    obtain ⟨v, v_nonneg, link, all_one⟩ := E.gap_mul_alpha i
    have signs (differ : E.multiplier i ≠ E.tightness) (ψ : 0 < E.tightness) :
        0 < (E.tightness - E.multiplier i) * E.alpha (E.holding i) := by
      have v_pos : 0 < v := v_nonneg.lt_of_ne fun zero => spread.ne (by
        rw [all_one zero.symm differ low low_priced, all_one zero.symm differ high high_priced])
      exact (mul_pos_iff_of_pos_left (E.aversion_pos i)).mp (link ▸ mul_pos ψ v_pos)
    refine ⟨fun tight => ?_, fun loose => ?_⟩
    · have limited := (E.multiplier_pos_iff i).mp (E.tightness_nonneg.trans_lt tight)
      by_contra! wrong
      exact absurd (signs tight.ne' (E.tightness_pos_iff.mpr ⟨i, limited⟩))
        (not_lt.mpr (mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr tight.le) wrong))
    · exact (mul_pos_iff_of_pos_left (sub_pos.mpr loose)).mp (signs loose.ne ((E.multiplier_nonneg i).trans_lt loose))

/-- An investor who can borrow all they want gains as soon as the limit binds for somebody else. -/
theorem free_investor_gains (low_priced : S.cost low ≠ 0) (high_priced : S.cost high ≠ 0)
    (spread : E.beta low < E.beta high) {i : Investor} (free : ¬ E.LimitBinds i) (limited : ∃ j, E.LimitBinds j) :
    0 < E.alpha (E.holding i) := by
  rw [← multiplier_pos_iff, not_lt] at free
  exact ((E.who_pays low_priced high_priced spread).2 i).2 (free.trans_lt (E.tightness_pos_iff.mpr limited))

/-- **Proposition 5, first part.** An investor whose limit binds more than average holds a portfolio with a beta above one, if they have money in the
market at all. -/
theorem tight_limit_means_high_beta (low_priced : S.cost low ≠ 0) (high_priced : S.cost high ≠ 0)
    (spread : E.beta low < E.beta high) {i : Investor} (invested : 0 < S.cost (E.holding i))
    (tight : E.tightness < E.multiplier i) : 1 < E.beta (E.holding i) := by
  have loses := ((E.who_pays low_priced high_priced spread).2 i).1 tight
  rw [E.alpha_eq invested.ne'] at loses
  by_contra! calm
  exact absurd loses (not_lt.mpr (mul_nonneg E.tightness_nonneg (mul_nonneg invested.le (sub_nonneg.mpr calm))))

end Equilibrium

section Example

/-- Four equally likely states: the results of two fair coins. -/
noncomputable def coins : Measure (Fin 4) := uniformOn Set.univ

instance : IsProbabilityMeasure coins := instIsProbabilityMeasure_uniformOn_univ

theorem mean_coins (f : Fin 4 → ℝ) : ∫ ω, f ω ∂coins = (f 0 + f 1 + f 2 + f 3) / 4 := by
  simp [coins, uniformOn, ProbabilityTheory.cond, integral_smul_measure, integral_count, Fin.sum_univ_four]
  ring

/-- A calm security, worth 3 ± 1 tomorrow, and a wild one, worth 6 ± 2. Both cost 1 today. -/
noncomputable def pair : Securities coins (Fin 2) where
  payoff := ![![4, 4, 2, 2], ![8, 4, 8, 4]]
  price := ![1, 1]
  riskless := 0
  payoff_mem _ := MemLp.of_discrete

theorem pair_cost (x : Fin 2 → ℝ) : pair.cost x = x 0 + x 1 := by simp [Securities.cost, pair]

theorem pair_reward (x : Fin 2 → ℝ) : pair.reward x = 2 * x 0 + 5 * x 1 := by
  simp [Securities.reward, Securities.payout, Securities.cost, pair, mean_coins]
  ring

theorem pair_covar (x y : Fin 2 → ℝ) : pair.covar x y = x 0 * y 0 + 4 * (x 1 * y 1) := by
  simp [Securities.covar, Securities.payout, covariance, pair, mean_coins]
  ring

/-- Investor 0 has two dollars and may not borrow; investor 1 is free to borrow. -/
noncomputable def two_investors : Equilibrium pair (Fin 2) where
  supply := ![3, 9 / 4]
  aversion := ![1, 1]
  margin := ![1, 0]
  wealth := ![2, 0]
  holding := ![![1, 1], ![2, 5 / 4]]
  aversion_pos i := by fin_cases i <;> simp
  margin_nonneg i := by fin_cases i <;> simp
  affordable i := by fin_cases i <;> simp [pair_cost]; norm_num
  best i x h := by
    fin_cases i <;> simp [pair_cost, Securities.utility, pair_reward, pair_covar] at h ⊢
    · nlinarith [sq_nonneg (x 0 - 1), sq_nonneg (x 1 - 1)]
    · nlinarith [sq_nonneg (x 0 - 2), sq_nonneg (x 1 - 5 / 4)]
  clearing := by funext s; fin_cases s <;> simp <;> norm_num
  value_pos := by simp [pair_cost]; norm_num
  risk_pos := by simp [pair_covar]; norm_num

/-- **The assumptions can hold together**, with a limit that binds for one investor and not for the other, and with
betas 7/13 and 21/13. -/
theorem assumptions_are_possible : two_investors.LimitBinds 0 ∧ ¬ two_investors.LimitBinds 1
    ∧ two_investors.beta (Pi.single 0 1) = 7 / 13 ∧ two_investors.beta (Pi.single 1 1) = 21 / 13 := by
  refine ⟨⟨![2, 5 / 4], ?_⟩, fun ⟨x, better⟩ => ?_, ?_, ?_⟩
  · simp [two_investors, Securities.utility, pair_reward, pair_covar]
    norm_num
  · exact absurd (two_investors.best 1 x (by simp [two_investors])) (not_le.mpr better)
  · have := two_investors.beta_mul_cost (x := Pi.single 0 1) (by simp [pair_cost])
    simp [pair_cost, pair_covar, two_investors] at this
    simp [two_investors, this]
    norm_num
  · have := two_investors.beta_mul_cost (x := Pi.single 1 1) (by simp [pair_cost])
    simp [pair_cost, pair_covar, two_investors] at this
    simp [two_investors, this]
    norm_num

end Example

end BettingAgainstBeta
