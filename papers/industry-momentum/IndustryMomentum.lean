module

public import Mathlib.MeasureTheory.Function.L2Space

/-!
# Moskowitz and Grinblatt (1999), equations (4) to (6): how much of momentum is momentum of industries?

The strategy holds each stock in proportion to its past return minus the average past return. Its profit is the sum of a
strategy between industries, which holds all stocks of an industry alike, and one within industries, which compares a stock only
with its own industry. The paper calls the second one industry-neutral. Whatever happens to a whole industry cancels in it, so
its expected profit shows whether the news of single companies is absorbed slowly.
-/

@[expose] public section

open MeasureTheory Finset

namespace IndustryMomentum

variable {Ω Stock Industry : Type*} [MeasurableSpace Ω] [Fintype Stock] [DecidableEq Industry]

/-- Average over all stocks. -/
noncomputable def average (x : Stock → ℝ) : ℝ := (∑ i, x i) / Fintype.card Stock

/-- The stocks in the industry of stock `i`. -/
def peers (industry : Stock → Industry) (i : Stock) : Finset Stock := {j | industry j = industry i}

/-- Average over the industry of stock `i`. -/
noncomputable def industryAverage (industry : Stock → Industry) (x : Stock → ℝ) (i : Stock) : ℝ :=
  (∑ j ∈ peers industry i, x j) / #(peers industry i)

/-- Momentum profit, equation (4): each stock is held in proportion to its past return `x` minus the average, and earns `y`. -/
noncomputable def profit (x y : Stock → ℝ) : ℝ := average fun i => (x i - average x) * (y i - average y)

/-- Profit of industry momentum: every stock is held as if it had the past return of its industry. -/
noncomputable def between (industry : Stock → Industry) (x y : Stock → ℝ) : ℝ :=
  average fun i => (industryAverage industry x i - average x) * (industryAverage industry y i - average y)

/-- Profit of the industry-neutral strategy: each stock is compared only with its own industry. -/
noncomputable def within (industry : Stock → Industry) (x y : Stock → ℝ) : ℝ :=
  average fun i => (x i - industryAverage industry x i) * (y i - industryAverage industry y i)

variable (industry : Stock → Industry)

omit [DecidableEq Industry] in
theorem average_add (x y : Stock → ℝ) : (average fun i => x i + y i) = average x + average y := by
  simp only [average, sum_add_distrib, add_div]

theorem peers_card_ne_zero (i : Stock) : (#(peers industry i) : ℝ) ≠ 0 :=
  Nat.cast_ne_zero.mpr (card_ne_zero_of_mem (by simp [peers] : i ∈ peers industry i))

theorem peers_congr {i j : Stock} (h : industry i = industry j) : peers industry i = peers industry j := by
  simp [peers, h]

/-- Replacing returns by industry averages changes no sum with weights that are equal inside each industry. -/
theorem sum_industryAverage (x g : Stock → ℝ) (alike : ∀ i j, industry i = industry j → g i = g j) :
    ∑ i, industryAverage industry x i * g i = ∑ i, x i * g i := by
  have left (i : Stock) : industryAverage industry x i * g i
      = ∑ j, if industry j = industry i then x j * (g j / #(peers industry j)) else 0 := by
    rw [← sum_filter, industryAverage, div_mul_eq_mul_div, sum_mul, sum_div]
    refine sum_congr rfl fun j hj => ?_
    have h : industry j = industry i := by simpa [peers] using hj
    rw [peers_congr industry h, alike j i h, mul_div_assoc]
  rw [sum_congr rfl fun i _ => left i, sum_comm]
  refine sum_congr rfl fun j _ => ?_
  have same : (∑ i, if industry j = industry i then x j * (g j / #(peers industry j)) else 0)
      = ∑ i ∈ peers industry j, x j * (g j / #(peers industry j)) := by
    rw [peers, sum_filter]
    exact sum_congr rfl fun i _ => by simp only [eq_comm]
  rw [same, sum_const, nsmul_eq_mul]
  have := peers_card_ne_zero industry j
  field_simp

theorem industryAverage_alike (x : Stock → ℝ) (i j : Stock) (h : industry i = industry j) :
    industryAverage industry x i = industryAverage industry x j := by
  simp only [industryAverage, peers_congr industry h]

/-- **The split.** In every month and for every list of industries, the profit of stock momentum is the profit of industry
momentum plus the profit of the industry-neutral strategy. Nothing is left over and nothing is counted twice. -/
theorem split (x y : Stock → ℝ) : profit x y = between industry x y + within industry x y := by
  have first := sum_industryAverage industry x (fun i => industryAverage industry y i - average y)
    fun i j h => by rw [industryAverage_alike industry y i j h]
  have second := sum_industryAverage industry y (fun i => industryAverage industry x i - average x)
    fun i j h => by rw [industryAverage_alike industry x i j h]
  simp only [profit, between, within, average, ← add_div, ← sum_add_distrib]
  congr 1
  rw [← sub_eq_zero, ← sum_sub_distrib]
  have cross : ∀ i, (x i - average x) * (y i - average y)
      - ((industryAverage industry x i - average x) * (industryAverage industry y i - average y)
        + (x i - industryAverage industry x i) * (y i - industryAverage industry y i))
      = (x i * (industryAverage industry y i - average y) - industryAverage industry x i * (industryAverage industry y i - average y))
        + (y i * (industryAverage industry x i - average x)
          - industryAverage industry y i * (industryAverage industry x i - average x)) := fun i => by ring
  simp only [average] at cross first second ⊢
  rw [sum_congr rfl fun i _ => cross i, sum_add_distrib, sum_sub_distrib, sum_sub_distrib, first, second, sub_self, sub_self, add_zero]

/-- The return process (1) of the paper with one economy-wide factor, for two consecutive periods. Each stock has its own expected
return, its own sensitivity to the factor, the shock of its industry and its own news. The shocks of industries may be anything,
also related to their past or to everything else. The news of a company may be related to its own past, but not to the factor or
to the news of other companies of its industry. -/
structure Model (P : Measure Ω) (industry : Stock → Industry) where
  mean : Stock → ℝ
  beta : Stock → ℝ
  oldFactor : Ω → ℝ
  newFactor : Ω → ℝ
  oldShock : Industry → Ω → ℝ
  newShock : Industry → Ω → ℝ
  oldNews : Stock → Ω → ℝ
  newNews : Stock → Ω → ℝ
  oldFactor_mem : MemLp oldFactor 2 P
  newFactor_mem : MemLp newFactor 2 P
  oldShock_mem : ∀ k, MemLp (oldShock k) 2 P
  newShock_mem : ∀ k, MemLp (newShock k) 2 P
  oldNews_mem : ∀ i, MemLp (oldNews i) 2 P
  newNews_mem : ∀ i, MemLp (newNews i) 2 P
  oldFactor_mean : ∫ ω, oldFactor ω ∂P = 0
  newFactor_mean : ∫ ω, newFactor ω ∂P = 0
  oldNews_mean : ∀ i, ∫ ω, oldNews i ω ∂P = 0
  newNews_mean : ∀ i, ∫ ω, newNews i ω ∂P = 0
  newFactor_oldNews : ∀ i, ∫ ω, newFactor ω * oldNews i ω ∂P = 0
  newNews_oldFactor : ∀ i, ∫ ω, newNews i ω * oldFactor ω ∂P = 0
  news_across : ∀ i j, i ≠ j → industry i = industry j → ∫ ω, newNews i ω * oldNews j ω ∂P = 0

namespace Model

variable {industry} {P : Measure Ω} (M : Model P industry)

/-- What stock `i` earned in the formation period apart from the shock of its industry. -/
def oldOwn (ω : Ω) (i : Stock) : ℝ := M.mean i + M.beta i * M.oldFactor ω + M.oldNews i ω

/-- What stock `i` earns in the holding period apart from the shock of its industry. -/
def newOwn (ω : Ω) (i : Stock) : ℝ := M.mean i + M.beta i * M.newFactor ω + M.newNews i ω

/-- Return of stock `i` in the formation period. -/
def oldReturn (ω : Ω) (i : Stock) : ℝ := M.oldOwn ω i + M.oldShock (industry i) ω

/-- Return of stock `i` in the holding period. -/
def newReturn (ω : Ω) (i : Stock) : ℝ := M.newOwn ω i + M.newShock (industry i) ω

/-- Covariance of the factor with its own past. -/
noncomputable def factorMomentum : ℝ := ∫ ω, M.newFactor ω * M.oldFactor ω ∂P

/-- Covariance of a company's news with its own past; positive when prices react too slowly. -/
noncomputable def slowReaction (i : Stock) : ℝ := ∫ ω, M.newNews i ω * M.oldNews i ω ∂P

/-- Average slow reaction, where the only company of an industry counts nothing and one of many counts fully. -/
noncomputable def slowNews : ℝ := average fun i => (1 - 1 / #(peers industry i)) * M.slowReaction i

end Model

/-- A shock that hits all stocks of an industry alike cancels in the industry-neutral strategy. -/
theorem shock_cancels (x : Stock → ℝ) (z : Industry → ℝ) (i : Stock) :
    (x i + z (industry i)) - industryAverage industry (fun j => x j + z (industry j)) i = x i - industryAverage industry x i := by
  have h : ∑ j ∈ peers industry i, z (industry j) = #(peers industry i) * z (industry i) := by
    rw [← nsmul_eq_mul, ← sum_const]
    exact sum_congr rfl fun j hj => by rw [show industry j = industry i by simpa [peers] using hj]
  have := peers_card_ne_zero industry i
  simp only [industryAverage, sum_add_distrib, h]
  field_simp
  ring

/-- The industry-neutral profit in a form with fewer products. -/
theorem within_eq (x y : Stock → ℝ) :
    within industry x y = average fun i => y i * x i - (∑ j ∈ peers industry i, y i * x j) / #(peers industry i) := by
  have first := sum_industryAverage industry y (fun i => industryAverage industry x i)
    fun i j h => industryAverage_alike industry x i j h
  have second := sum_industryAverage industry x (fun i => industryAverage industry y i)
    fun i j h => industryAverage_alike industry y i j h
  simp only [within, average]
  congr 1
  have term (i : Stock) : (x i - industryAverage industry x i) * (y i - industryAverage industry y i)
      = (y i * x i - y i * industryAverage industry x i)
        - (x i * industryAverage industry y i - industryAverage industry x i * industryAverage industry y i) := by ring
  rw [sum_congr rfl fun i _ => term i, sum_sub_distrib, sum_sub_distrib (f := fun i => x i * industryAverage industry y i), second,
    sub_self, sub_zero]
  exact sum_congr rfl fun i _ => by rw [industryAverage, ← mul_sum, mul_div_assoc]

variable {industry} {P : Measure Ω} [IsProbabilityMeasure P] (M : Model P industry)

omit [Fintype Stock] [DecidableEq Industry] in
theorem oldOwn_mem (i : Stock) : MemLp (fun ω => M.oldOwn ω i) 2 P :=
  ((memLp_const (M.mean i)).add (M.oldFactor_mem.const_mul (M.beta i))).add (M.oldNews_mem i)

omit [Fintype Stock] [DecidableEq Industry] in
theorem newOwn_mem (i : Stock) : MemLp (fun ω => M.newOwn ω i) 2 P :=
  ((memLp_const (M.mean i)).add (M.newFactor_mem.const_mul (M.beta i))).add (M.newNews_mem i)

omit [Fintype Stock] [DecidableEq Industry] in
open Classical in
/-- Expected product of the new own return of one stock and the old own return of another of the same industry. -/
theorem expected_product (i j : Stock) (same : industry i = industry j) :
    ∫ ω, M.newOwn ω i * M.oldOwn ω j ∂P
      = M.mean i * M.mean j + M.beta i * M.beta j * M.factorMomentum + if i = j then M.slowReaction i else 0 := by
  have nf := M.newFactor_mem.integrable one_le_two
  have of := M.oldFactor_mem.integrable one_le_two
  have nn := (M.newNews_mem i).integrable one_le_two
  have on := (M.oldNews_mem j).integrable one_le_two
  have ff : Integrable (fun ω => M.newFactor ω * M.oldFactor ω) P := M.newFactor_mem.integrable_mul M.oldFactor_mem
  have fn : Integrable (fun ω => M.newFactor ω * M.oldNews j ω) P := M.newFactor_mem.integrable_mul (M.oldNews_mem j)
  have nf' : Integrable (fun ω => M.newNews i ω * M.oldFactor ω) P := (M.newNews_mem i).integrable_mul M.oldFactor_mem
  have nn' : Integrable (fun ω => M.newNews i ω * M.oldNews j ω) P := (M.newNews_mem i).integrable_mul (M.oldNews_mem j)
  have expand : (fun ω => M.newOwn ω i * M.oldOwn ω j) = fun ω =>
      M.mean i * M.mean j + (M.mean i * M.beta j) * M.oldFactor ω + M.mean i * M.oldNews j ω
        + (M.beta i * M.mean j) * M.newFactor ω + (M.beta i * M.beta j) * (M.newFactor ω * M.oldFactor ω)
        + M.beta i * (M.newFactor ω * M.oldNews j ω) + M.mean j * M.newNews i ω
        + M.beta j * (M.newNews i ω * M.oldFactor ω) + M.newNews i ω * M.oldNews j ω := by
    funext ω
    simp only [Model.newOwn, Model.oldOwn]
    ring
  have last : ∫ ω, M.newNews i ω * M.oldNews j ω ∂P = if i = j then M.slowReaction i else 0 := by
    split_ifs with h
    · subst h; rfl
    · exact M.news_across i j h same
  rw [expand]
  rw [integral_add (by fun_prop) nn', integral_add (by fun_prop) (nf'.const_mul _),
    integral_add (by fun_prop) (nn.const_mul _), integral_add (by fun_prop) (fn.const_mul _),
    integral_add (by fun_prop) (ff.const_mul _), integral_add (by fun_prop) (nf.const_mul _),
    integral_add (by fun_prop) (on.const_mul _), integral_add (by fun_prop) (of.const_mul _)]
  simp only [integral_const_mul, integral_const, probReal_univ, one_smul, M.oldFactor_mean, M.newFactor_mean,
    M.oldNews_mean, M.newNews_mean, M.newFactor_oldNews, M.newNews_oldFactor, last, Model.factorMomentum]
  ring

omit [IsProbabilityMeasure P] in
/-- The industry-neutral profit does not contain the shocks of industries. -/
theorem within_own (ω : Ω) :
    within industry (M.oldReturn ω) (M.newReturn ω) = within industry (M.oldOwn ω) (M.newOwn ω) := by
  simp only [within]
  congr 1
  funext i
  exact congrArg₂ (· * ·) (shock_cancels industry (M.oldOwn ω) (fun k => M.oldShock k ω) i)
    (shock_cancels industry (M.newOwn ω) (fun k => M.newShock k ω) i)

/-- **What the industry-neutral strategy measures.** Whatever the shocks of industries do, its expected profit has only three
sources: expected returns and sensitivities that differ inside industries, and company news that prices absorb slowly. -/
theorem industry_neutral_profit :
    ∫ ω, within industry (M.oldReturn ω) (M.newReturn ω) ∂P
      = within industry M.mean M.mean + within industry M.beta M.beta * M.factorMomentum + M.slowNews := by
  classical
  have product (i j : Stock) : Integrable (fun ω => M.newOwn ω i * M.oldOwn ω j) P :=
    (newOwn_mem M i).integrable_mul (oldOwn_mem M j)
  have rest (i : Stock) : Integrable (fun ω => (∑ j ∈ peers industry i, M.newOwn ω i * M.oldOwn ω j) / #(peers industry i)) P :=
    (integrable_finsetSum _ fun j _ => product i j).div_const _
  have one (i : Stock) : ∫ ω, (M.newOwn ω i * M.oldOwn ω i
        - (∑ j ∈ peers industry i, M.newOwn ω i * M.oldOwn ω j) / #(peers industry i)) ∂P
      = (M.mean i * M.mean i - (∑ j ∈ peers industry i, M.mean i * M.mean j) / #(peers industry i))
        + (M.beta i * M.beta i - (∑ j ∈ peers industry i, M.beta i * M.beta j) / #(peers industry i)) * M.factorMomentum
        + (1 - 1 / #(peers industry i)) * M.slowReaction i := by
    have inside : ∑ j ∈ peers industry i, ∫ ω, M.newOwn ω i * M.oldOwn ω j ∂P
        = ∑ j ∈ peers industry i, (M.mean i * M.mean j + M.beta i * M.beta j * M.factorMomentum
          + if i = j then M.slowReaction i else 0) :=
      sum_congr rfl fun j hj => expected_product M i j (by simpa [peers, eq_comm] using hj)
    have self : i ∈ peers industry i := by simp [peers]
    rw [integral_sub (product i i) (rest i), integral_div, integral_finsetSum _ fun j _ => product i j, inside,
      expected_product M i i rfl, sum_add_distrib, sum_add_distrib, sum_ite_eq, ite_eq_left self, ite_eq_left rfl, ← sum_mul]
    ring
  have both (i : Stock) : Integrable (fun ω => M.newOwn ω i * M.oldOwn ω i
      - (∑ j ∈ peers industry i, M.newOwn ω i * M.oldOwn ω j) / #(peers industry i)) P := (product i i).sub (rest i)
  simp only [within_own]
  simp only [within_eq, Model.slowNews, average]
  rw [integral_div, integral_finsetSum _ fun i _ => both i, sum_congr rfl fun i _ => one i,
    sum_add_distrib, sum_add_distrib, ← sum_mul]
  ring

/-- **The answer to the title.** If expected returns do not differ inside industries and the factor has no momentum, as the paper
argues, then all expected momentum profit is industry momentum exactly when prices absorb company news at once, on average. -/
theorem all_is_industry_iff (same_mean : within industry M.mean M.mean = 0) (no_factor_momentum : M.factorMomentum = 0) :
    ∫ ω, profit (M.oldReturn ω) (M.newReturn ω) ∂P = ∫ ω, between industry (M.oldReturn ω) (M.newReturn ω) ∂P
      ↔ M.slowNews = 0 := by
  have old (i : Stock) : MemLp (fun ω => M.oldReturn ω i) 2 P := (oldOwn_mem M i).add (M.oldShock_mem _)
  have new (i : Stock) : MemLp (fun ω => M.newReturn ω i) 2 P := (newOwn_mem M i).add (M.newShock_mem _)
  have mean {f : Ω → Stock → ℝ} (h : ∀ i, MemLp (fun ω => f ω i) 2 P) : MemLp (fun ω => average (f ω)) 2 P := by
    simpa only [average, div_eq_mul_inv, mul_comm] using (memLp_finsetSum univ fun i _ => h i).const_mul (Fintype.card Stock : ℝ)⁻¹
  have group {f : Ω → Stock → ℝ} (h : ∀ i, MemLp (fun ω => f ω i) 2 P) (i : Stock) :
      MemLp (fun ω => industryAverage industry (f ω) i) 2 P := by
    simpa only [industryAverage, div_eq_mul_inv, mul_comm] using
      (memLp_finsetSum (peers industry i) fun j _ => h j).const_mul (#(peers industry i) : ℝ)⁻¹
  have one : Integrable (fun ω => between industry (M.oldReturn ω) (M.newReturn ω)) P :=
    (integrable_finsetSum _ fun i _ => ((group old i).sub (mean old)).integrable_mul ((group new i).sub (mean new))).div_const _
  have two : Integrable (fun ω => within industry (M.oldReturn ω) (M.newReturn ω)) P :=
    (integrable_finsetSum _ fun i _ => ((old i).sub (group old i)).integrable_mul ((new i).sub (group new i))).div_const _
  simp only [split industry]
  rw [integral_add one two, industry_neutral_profit, same_mean, no_factor_momentum, mul_zero, zero_add, zero_add, add_eq_left]

/-- The assumptions are possible together: two industries of two stocks, one whose price rises twice and one whose price falls
twice. All momentum is then momentum of industries, and there is some. -/
noncomputable example : ∃ M : Model (Measure.dirac ()) (Prod.fst : Bool × Bool → Bool),
    within Prod.fst M.mean M.mean = 0 ∧ M.factorMomentum = 0 ∧ M.slowNews = 0
      ∧ ∫ ω, profit (M.oldReturn ω) (M.newReturn ω) ∂(Measure.dirac ()) = 1 := by
  refine ⟨{ mean := 0, beta := 0, oldFactor := 0, newFactor := 0, oldNews := 0, newNews := 0
            oldShock := fun k _ => if k then 1 else -1, newShock := fun k _ => if k then 1 else -1
            oldFactor_mem := MemLp.zero, newFactor_mem := MemLp.zero
            oldShock_mem := fun _ => memLp_const _, newShock_mem := fun _ => memLp_const _
            oldNews_mem := fun _ => MemLp.zero, newNews_mem := fun _ => MemLp.zero
            oldFactor_mean := by simp, newFactor_mean := by simp, oldNews_mean := by simp, newNews_mean := by simp
            newFactor_oldNews := by simp, newNews_oldFactor := by simp, news_across := by simp }, ?_, ?_, ?_, ?_⟩
  · simp [within, average, industryAverage]
  · simp [Model.factorMomentum]
  · simp [Model.slowNews, Model.slowReaction, average]
  · simp [profit, average, Model.oldReturn, Model.newReturn, Model.oldOwn, Model.newOwn, Fintype.sum_prod_type]
    norm_num

end IndustryMomentum
