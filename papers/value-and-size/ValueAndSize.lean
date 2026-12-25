module

public import Mathlib.Probability.Moments.Variance
public import Mathlib.Probability.Distributions.Uniform

/-!
# Fama and French (1993): a premium needs a shared risk, and the intercepts are the test

The paper argues from two statements.

* If prices are rational, size and book-to-market "must proxy for sensitivity to common (shared and thus
  undiversifiable) risk factors in returns" (pp. 4-5). This is `value_premium_needs_shared_risk`. It
  follows from the theorem of Ross (1976), `unexplained_premiums_are_bounded`.
* The factors are enough if "the intercepts in the time-series regressions" are zero (p. 31). This is
  `zero_intercepts_iff_priced`.

`P[x]` is an expected value, `Var[x; P]` a variance, `cov[x, y; P]` a covariance.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace ValueAndSize

variable {Ω Stock Factor : Type*} [MeasurableSpace Ω] {P : Measure Ω} [Fintype Factor]

/-! ## The market -/

/-- Returns above the Treasury bill. Every stock has a premium, a slope on each common shock, and
news of its own. Shocks and news are surprises, so their expected value is zero. -/
structure Market (P : Measure Ω) (Stock Factor : Type*) where
  premium : Stock → ℝ
  slope : Stock → Factor → ℝ
  shock : Factor → Ω → ℝ
  news : Stock → Ω → ℝ
  shock_mem : ∀ k, MemLp (shock k) 2 P
  news_mem : ∀ i, MemLp (news i) 2 P
  shock_mean : ∀ k, P[shock k] = 0
  news_mean : ∀ i, P[news i] = 0

namespace Market

variable (M : Market P Stock Factor)

/-- The part of a return that nobody expected. -/
def surprise (i : Stock) (ω : Ω) : ℝ := ∑ k, M.slope i k * M.shock k ω + M.news i ω

/-- Return of stock `i` above the Treasury bill. -/
def excess (i : Stock) (ω : Ω) : ℝ := M.premium i + M.surprise i ω

/-- **Rational prices.** `m` says what a dollar is worth to investors in each state of the world, typically
more in bad times. The same `m` prices every stock: buying one with borrowed money costs nothing and is worth
nothing, and so is selling it short. Real markets break this where a short sale is expensive or forbidden. Of
`m` itself we only ask that a dollar is worth something on average. That is less than "rational" says: investors
may judge badly, as long as one `m` fits all stocks. -/
structure Rational (m : Ω → ℝ) : Prop where
  mem : MemLp m 2 P
  positive : 0 < P[m]
  worth_nothing : ∀ i, ∫ ω, m ω * M.excess i ω ∂P = 0

/-- **Company news can be diversified away:** the variance that it leaves in a portfolio is at most
`noise ^ 2` times the sum of the squared weights. Companies may share some news, for example inside an
industry, but not so much that it survives in a portfolio of many small positions. -/
def Diversifiable [Fintype Stock] (noise : ℝ) : Prop :=
  ∀ w : Stock → ℝ, Var[fun ω => ∑ i, w i * M.news i ω; P] ≤ noise ^ 2 * ∑ i, w i ^ 2

/-- What investors ask for one unit of sensitivity to factor `k`: a premium if its shock is bad
when a dollar is worth much. -/
noncomputable def reward (m : Ω → ℝ) (k : Factor) : ℝ := -cov[m, M.shock k; P] / P[m]

/-- The part of a premium that the slopes on the common factors do not explain. -/
noncomputable def unexplained (m : Ω → ℝ) (i : Stock) : ℝ := M.premium i - ∑ k, M.slope i k * M.reward m k

end Market

/-- The square of the best expected return per unit of risk that this value of a dollar allows, see `no_position_beats_bestReward`. The stocks
of a market may offer less. It is large only if the value of a dollar swings a lot from one state of the world to another. -/
noncomputable def bestReward (P : Measure Ω) (m : Ω → ℝ) : ℝ := Var[m; P] / P[m] ^ 2

/-! ## Rational prices leave little unexplained -/

variable [IsProbabilityMeasure P] (M : Market P Stock Factor) {m : Ω → ℝ} {noise : ℝ}

/-- Cauchy and Schwarz: a covariance is at most the product of the standard deviations. -/
theorem covariance_sq_le {x y : Ω → ℝ} (hx : MemLp x 2 P) (hy : MemLp y 2 P) :
    cov[x, y; P] ^ 2 ≤ Var[x; P] * Var[y; P] := by
  have parabola (t : ℝ) : 0 ≤ Var[y; P] * (t * t) + 2 * cov[x, y; P] * t + Var[x; P] := by
    have := variance_nonneg (x + t • y) P
    rw [variance_add hx (hy.const_smul t), variance_smul, covariance_smul_right] at this
    linarith
  have := discrim_le_zero parabola
  rw [discrim] at this
  linarith

omit [Fintype Factor] in
/-- Hansen and Jagannathan (1991): if a position costs nothing and is worth nothing, its squared
expected return is at most `bestReward` times its variance. -/
theorem no_position_beats_bestReward {x : Ω → ℝ} (m_mem : MemLp m 2 P) (positive : 0 < P[m]) (x_mem : MemLp x 2 P)
    (worth_nothing : ∫ ω, m ω * x ω ∂P = 0) : P[x] ^ 2 ≤ bestReward P m * Var[x; P] := by
  have cauchy := covariance_sq_le m_mem x_mem
  have price : cov[m, x; P] = -(P[m] * P[x]) := by
    rw [covariance_eq_sub m_mem x_mem]
    simp [worth_nothing]
  rw [price, neg_sq, mul_pow] at cauchy
  rw [bestReward, div_mul_eq_mul_div, le_div_iff₀ (by positivity)]
  linarith

omit [IsProbabilityMeasure P] in
theorem shared_mem (i : Stock) : MemLp (fun ω => ∑ k, M.slope i k * M.shock k ω) 2 P :=
  memLp_finsetSum _ fun k _ => (M.shock_mem k).const_mul _

omit [IsProbabilityMeasure P] in
theorem surprise_mem (i : Stock) : MemLp (M.surprise i) 2 P := (shared_mem M i).add (M.news_mem i)

theorem excess_mem (i : Stock) : MemLp (M.excess i) 2 P := (memLp_const _).add (surprise_mem M i)

/-- The premium is the expected excess return. -/
theorem expected_excess (i : Stock) : P[M.excess i] = M.premium i := by
  have shocks : ∀ k ∈ (univ : Finset Factor), Integrable (fun ω => M.slope i k * M.shock k ω) P := fun k _ =>
    ((M.shock_mem k).integrable one_le_two).const_mul _
  have nothing : P[M.surprise i] = 0 := by
    simp only [Market.surprise]
    rw [integral_add (integrable_finsetSum _ shocks) ((M.news_mem i).integrable one_le_two), integral_finsetSum _ shocks]
    simp [integral_const_mul, M.shock_mean, M.news_mean]
  simp only [Market.excess]
  rw [integral_add (integrable_const _) ((surprise_mem M i).integrable one_le_two), nothing]
  simp

theorem covariance_excess {x : Ω → ℝ} (hx : MemLp x 2 P) (i : Stock) :
    cov[x, M.excess i; P] = ∑ k, M.slope i k * cov[x, M.shock k; P] + cov[x, M.news i; P] := by
  have drop : cov[x, M.excess i; P] = cov[x, M.surprise i; P] :=
    covariance_const_add_right ((surprise_mem M i).integrable one_le_two) _
  have split : cov[x, M.surprise i; P] = cov[x, fun ω => ∑ k, M.slope i k * M.shock k ω; P] + cov[x, M.news i; P] :=
    covariance_add_right hx (shared_mem M i) (M.news_mem i)
  rw [drop, split, covariance_fun_sum_right (fun k => (M.shock_mem k).const_mul _) hx]
  simp only [covariance_const_mul_right]

/-- What the factors leave unexplained is what investors ask for the news of the company itself. -/
theorem unexplained_eq (rational : M.Rational m) (i : Stock) : M.unexplained m i = -cov[m, M.news i; P] / P[m] := by
  have positive := rational.positive.ne'
  have split := covariance_excess M rational.mem i
  have price : cov[m, M.excess i; P] = -(P[m] * M.premium i) := by
    rw [covariance_eq_sub rational.mem (excess_mem M i), expected_excess]
    simp [rational.worth_nothing i]
  simp only [Market.unexplained, Market.reward, mul_div_assoc', ← Finset.sum_div, mul_neg, Finset.sum_neg_distrib]
  field_simp
  linarith

/-- **Ross (1976), the model behind the paper's test.** With rational prices and news that can be
diversified away, the unexplained premiums are small together: their squares add up to at most a fixed
number, however many stocks there are. Among many stocks almost all are then paid for their slopes
alone, up to a small error. -/
theorem unexplained_premiums_are_bounded [Fintype Stock] (rational : M.Rational m) (diversifiable : M.Diversifiable noise) :
    ∑ i, M.unexplained m i ^ 2 ≤ noise ^ 2 * bestReward P m := by
  -- hold the news of every company in proportion to its price
  let price (i : Stock) : ℝ := cov[m, M.news i; P]
  have mem : MemLp (fun ω => ∑ i, price i * M.news i ω) 2 P := memLp_finsetSum _ fun i _ => (M.news_mem i).const_mul _
  have cost : cov[m, fun ω => ∑ i, price i * M.news i ω; P] = ∑ i, price i ^ 2 := by
    rw [covariance_fun_sum_right (fun i => (M.news_mem i).const_mul _) rational.mem]
    simp only [covariance_const_mul_right, sq, price]
  have cauchy := covariance_sq_le rational.mem mem
  rw [cost] at cauchy
  have total : ∑ i, price i ^ 2 ≤ Var[m; P] * noise ^ 2 := by
    rcases (Finset.sum_nonneg fun i (_ : i ∈ univ) => sq_nonneg (price i)).eq_or_lt with zero | positive
    · rw [← zero]
      exact mul_nonneg (variance_nonneg _ _) (sq_nonneg _)
    · have := mul_le_mul_of_nonneg_left (diversifiable price) (variance_nonneg m P)
      exact le_of_mul_le_mul_right (by linarith) positive
  have positive := rational.positive
  simp only [unexplained_eq M rational, div_pow, neg_sq, ← Finset.sum_div, bestReward, mul_div_assoc']
  gcongr
  linarith

/-! ## A premium of many companies needs a shared risk -/

/-- For any weights: the premium of a portfolio is what investors ask for its slopes on the common factors,
up to an error of at most `noise * √bestReward * √(∑ w²)`. With many small positions the error vanishes. -/
theorem premium_is_pay_for_slopes [Fintype Stock] (rational : M.Rational m) (diversifiable : M.Diversifiable noise)
    (w : Stock → ℝ) : (∑ i, w i * M.premium i - ∑ k, (∑ i, w i * M.slope i k) * M.reward m k) ^ 2
      ≤ noise ^ 2 * bestReward P m * ∑ i, w i ^ 2 := by
  have same : ∑ i, w i * M.premium i - ∑ k, (∑ i, w i * M.slope i k) * M.reward m k = ∑ i, w i * M.unexplained m i := by
    simp only [Market.unexplained, mul_sub, Finset.sum_sub_distrib, Finset.mul_sum, Finset.sum_mul, ← mul_assoc]
    rw [Finset.sum_comm]
  rw [same]
  have cauchy := Finset.sum_mul_sq_le_sq_mul_sq univ w (M.unexplained m)
  have bound := mul_le_mul_of_nonneg_left (unexplained_premiums_are_bounded M rational diversifiable)
    (Finset.sum_nonneg fun i (_ : i ∈ univ) => sq_nonneg (w i))
  linarith

/-- Average over a group of companies. -/
noncomputable def average (group : Finset Stock) (x : Stock → ℝ) : ℝ := (∑ i ∈ group, x i) / #group

/-- **The central theme of the paper.** Buy `n` companies with high and sell `n` others with low
book-to-market equity, the same amount of each. If one `m` prices all stocks and company news can be
diversified away, a gap between their expected returns is only possible, once `n` is large enough for the
size of the gap, if the two groups differ in their average sensitivity to a common factor:
book-to-market then stands for a shared risk. -/
theorem value_premium_needs_shared_risk [Fintype Stock] (rational : M.Rational m) (diversifiable : M.Diversifiable noise)
    {high low : Finset Stock} (apart : Disjoint high low) {n : ℕ} (high_n : #high = n) (low_n : #low = n)
    {gap : ℝ} (positive : 0 < gap) (premium : gap ≤ average high M.premium - average low M.premium)
    (many : 2 * noise ^ 2 * bestReward P m < n * gap ^ 2) :
    ∃ k, average high (M.slope · k) ≠ average low (M.slope · k) := by
  classical
  have reward_nonneg : 0 ≤ bestReward P m := div_nonneg (variance_nonneg _ _) (sq_nonneg _)
  have some : (0 : ℝ) < n := by
    by_contra! none
    nlinarith [mul_nonneg (sq_nonneg noise) reward_nonneg, mul_nonpos_of_nonpos_of_nonneg none (sq_nonneg gap)]
  -- one unit spread over the high group, minus one unit spread over the low group
  let w (i : Stock) : ℝ := (if i ∈ high then 1 / (n : ℝ) else 0) - if i ∈ low then 1 / (n : ℝ) else 0
  have long_short (x : Stock → ℝ) : ∑ i, w i * x i = average high x - average low x := by
    simp only [w, sub_mul, ite_mul, zero_mul, Finset.sum_sub_distrib, Finset.sum_ite_mem, univ_inter, average, high_n,
      low_n, Finset.sum_div]
    congr 1 <;> exact Finset.sum_congr rfl fun i _ => by ring
  have squares : ∑ i, w i ^ 2 = 2 / n := by
    have each (i : Stock) : w i ^ 2 = (if i ∈ high then 1 / (n : ℝ) ^ 2 else 0) + if i ∈ low then 1 / (n : ℝ) ^ 2 else 0 := by
      by_cases a : i ∈ high
      · simp [w, a, Finset.disjoint_left.mp apart a]
      · by_cases b : i ∈ low <;> simp [w, a, b]
    simp only [each, Finset.sum_add_distrib, Finset.sum_ite_mem, univ_inter, sum_const, high_n, low_n, nsmul_eq_mul]
    field_simp
    norm_num
  by_contra! equal
  have paid := premium_is_pay_for_slopes M rational diversifiable w
  simp only [squares, long_short, equal, sub_self, zero_mul, Finset.sum_const_zero, sub_zero] at paid
  have least := (pow_le_pow_left₀ positive.le premium 2).trans paid
  rw [mul_div_assoc', le_div_iff₀ some] at least
  linarith

/-! ## The intercepts are the test -/

section Test

variable {Asset : Type*}

/-- `b` holds the slopes of the regression of the return `r` on the factor returns `F`: what is left
is uncorrelated with every factor. -/
def IsRegression (P : Measure Ω) (F : Factor → Ω → ℝ) (r : Ω → ℝ) (b : Factor → ℝ) : Prop :=
  ∀ j, cov[fun ω => r ω - ∑ k, b k * F k ω, F j; P] = 0

/-- The intercept of that regression, what a performance report calls alpha. -/
noncomputable def intercept (P : Measure Ω) (F : Factor → Ω → ℝ) (r : Ω → ℝ) (b : Factor → ℝ) : ℝ :=
  P[r] - ∑ k, b k * P[F k]

open Classical in
/-- The regression of a factor on all factors: slope one on itself and zero on the others. -/
theorem slope_of_factor {F : Factor → Ω → ℝ} (F_mem : ∀ k, MemLp (F k) 2 P)
    (distinct : ∀ c : Factor → ℝ, Var[fun ω => ∑ k, c k * F k ω; P] = 0 → c = 0) {j : Factor} {b : Factor → ℝ}
    (regression : IsRegression P F (F j) b) : b = fun k => if k = j then 1 else 0 := by
  let c (k : Factor) : ℝ := (if k = j then 1 else 0) - b k
  have mem : MemLp (fun ω => ∑ k, c k * F k ω) 2 P := memLp_finsetSum _ fun k _ => (F_mem k).const_mul _
  have rest : (fun ω => F j ω - ∑ k, b k * F k ω) = fun ω => ∑ k, c k * F k ω := by
    funext ω
    simp [c, sub_mul, Finset.sum_sub_distrib]
  have none : Var[fun ω => ∑ k, c k * F k ω; P] = 0 := by
    rw [← covariance_self mem.aemeasurable]
    conv_lhs => rw [covariance_fun_sum_right (fun k => (F_mem k).const_mul _) mem]
    exact Finset.sum_eq_zero fun k _ => by rw [covariance_const_mul_right, ← rest, regression k, mul_zero]
  funext k
  have := congrFun (distinct c none) k
  simp only [c, Pi.zero_apply] at this
  linarith

/-- The rewards are not free to choose: if some rewards per unit of slope explain the expected return of
every asset, each one is the average return of its own factor. -/
theorem reward_is_average_return {r : Asset → Ω → ℝ} (r_mem : ∀ a, MemLp (r a) 2 P) (factor : Factor → Asset)
    (distinct : ∀ c : Factor → ℝ, Var[fun ω => ∑ k, c k * r (factor k) ω; P] = 0 → c = 0)
    {slope : Asset → Factor → ℝ} (regression : ∀ a, IsRegression P (fun k => r (factor k)) (r a) (slope a))
    {reward : Factor → ℝ} (priced : ∀ a, P[r a] = ∑ k, slope a k * reward k) (j : Factor) :
    reward j = P[r (factor j)] := by
  classical
  rw [priced, slope_of_factor (fun k => r_mem (factor k)) distinct (regression (factor j))]
  simp

/-- **The paper's test.** The factors are portfolios that can be bought, so they are among the assets,
and no mix of them is free of risk. Then some reward per unit of slope explains the expected return of
every asset if and only if every intercept is zero. -/
theorem zero_intercepts_iff_priced {r : Asset → Ω → ℝ} (r_mem : ∀ a, MemLp (r a) 2 P) (factor : Factor → Asset)
    (distinct : ∀ c : Factor → ℝ, Var[fun ω => ∑ k, c k * r (factor k) ω; P] = 0 → c = 0)
    {slope : Asset → Factor → ℝ} (regression : ∀ a, IsRegression P (fun k => r (factor k)) (r a) (slope a)) :
    (∃ reward : Factor → ℝ, ∀ a, P[r a] = ∑ k, slope a k * reward k)
      ↔ ∀ a, intercept P (fun k => r (factor k)) (r a) (slope a) = 0 := by
  constructor
  · rintro ⟨reward, priced⟩ a
    simp only [intercept, ← reward_is_average_return r_mem factor distinct regression priced, priced a, sub_self]
  · intro zero
    exact ⟨fun k => P[r (factor k)], fun a => sub_eq_zero.mp (zero a)⟩

end Test

/-! ## The assumptions can hold together -/

section Example

/-- Three fair coins: the shock that all companies share, the news of a value company and the news of
a growth company. -/
abbrev Coins := Bool × Bool × Bool

noncomputable def fair : Measure Coins := .uniformOfFinset univ

instance : IsProbabilityMeasure fair := ⟨by
  rw [fair, Measure.uniformOfFinset_apply]
  simp [ENNReal.div_self]⟩

theorem average_of_coins (x : Coins → ℝ) : fair[x] = (∑ ω, x ω) / 8 := by
  have chance (ω : Coins) : fair.real {ω} = 1 / 8 := by simp [fair, Measure.real]
  rw [integral_fintype .of_finite]
  simp only [chance, smul_eq_mul, ← Finset.mul_sum]
  ring

def side (coin : Bool) : ℝ := if coin then 1 else -1

/-- The value company (`true`) has slope 1 and premium 1/2, the growth company slope -1 and premium -1/2. -/
noncomputable def coinMarket : Market fair Bool Unit where
  premium value := side value / 2
  slope value _ := side value
  shock _ ω := side ω.1
  news value ω := side (if value then ω.2.1 else ω.2.2)
  shock_mem _ := .of_discrete
  news_mem _ := .of_discrete
  shock_mean _ := by norm_num [average_of_coins, Fintype.sum_prod_type, side]
  news_mean value := by cases value <;> simp [average_of_coins, Fintype.sum_prod_type, side]

/-- In this market every assumption of `value_premium_needs_shared_risk` holds, with `noise = 1`, one
company on each side and a gap of 1, although both companies have risky news of their own. -/
theorem assumptions_are_possible :
    let m : Coins → ℝ := fun ω => 1 - side ω.1 / 2
    coinMarket.Rational m ∧ coinMarket.Diversifiable 1
      ∧ 1 ≤ average {true} coinMarket.premium - average {false} coinMarket.premium
      ∧ 2 * 1 ^ 2 * bestReward fair m < (1 : ℕ) * 1 ^ 2 := by
  intro m
  have total : fair[m] = 1 := by norm_num [m, average_of_coins, Fintype.sum_prod_type, side]
  refine ⟨⟨.of_discrete, by rw [total]; norm_num, fun i => ?_⟩, fun w => ?_, ?_, ?_⟩
  · cases i <;> simp [m, average_of_coins, Fintype.sum_prod_type, side, coinMarket, Market.excess, Market.surprise] <;>
      norm_num
  · rw [variance_eq_integral (measurable_of_finite _).aemeasurable]
    simp [average_of_coins, Fintype.sum_prod_type, side, coinMarket]
    linarith
  · simp [average, coinMarket, side]
    norm_num
  · rw [bestReward, variance_eq_integral (measurable_of_finite _).aemeasurable, total]
    simp [m, average_of_coins, Fintype.sum_prod_type, side]
    norm_num

/-- Nothing is missing from that list: in this market the theorem applies and finds the shared shock. -/
example : ∃ k, average {true} (coinMarket.slope · k) ≠ average {false} (coinMarket.slope · k) :=
  have ⟨rational, diversifiable, premium, many⟩ := assumptions_are_possible
  value_premium_needs_shared_risk coinMarket rational diversifiable (by simp) rfl rfl one_pos premium many

end Example

end ValueAndSize
