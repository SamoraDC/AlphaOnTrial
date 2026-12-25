module

public import Common
public import Mathlib.MeasureTheory.Function.L2Space

/-!
# Jegadeesh and Titman (1993), equation (3): where can momentum profits come from?

Stocks follow a one-factor model. The strategy holds each stock in proportion to its past return
minus the average past return. Its expected profit then has exactly three sources: some stocks always
earn more than others, the factor repeats itself, or the news of a company is absorbed slowly.

"Exactly three" depends on two assumptions that real markets break: no stock reacts to the factor with a
delay (`newNews_oldFactor`), and the news of one company does not foretell that of another (`news_across`).
Each of them would add a source of its own.
So would company news that foretells the factor (`newFactor_oldNews` excludes it).
-/

@[expose] public section

open MeasureTheory Finset

namespace Momentum

variable {Ω Stock : Type*} [MeasurableSpace Ω] [Fintype Stock]

/-- Average over all stocks. -/
noncomputable def average (x : Stock → ℝ) : ℝ := (∑ i, x i) / Fintype.card Stock

/-- Variance across stocks. -/
noncomputable def dispersion (x : Stock → ℝ) : ℝ := average fun i => (x i - average x) ^ 2

/-- The one-factor model (1) of the paper for two consecutive periods. All shocks have mean zero and
are uncorrelated, except that the factor and the news of a company may be related to their own past. -/
structure Model (P : Measure Ω) (Stock : Type*) [Fintype Stock] where
  mean : Stock → ℝ
  beta : Stock → ℝ
  oldFactor : Ω → ℝ
  newFactor : Ω → ℝ
  oldNews : Stock → Ω → ℝ
  newNews : Stock → Ω → ℝ
  oldFactor_mem : MemLp oldFactor 2 P
  newFactor_mem : MemLp newFactor 2 P
  oldNews_mem : ∀ i, MemLp (oldNews i) 2 P
  newNews_mem : ∀ i, MemLp (newNews i) 2 P
  oldFactor_mean : ∫ ω, oldFactor ω ∂P = 0
  newFactor_mean : ∫ ω, newFactor ω ∂P = 0
  oldNews_mean : ∀ i, ∫ ω, oldNews i ω ∂P = 0
  newNews_mean : ∀ i, ∫ ω, newNews i ω ∂P = 0
  newFactor_oldNews : ∀ i, ∫ ω, newFactor ω * oldNews i ω ∂P = 0
  newNews_oldFactor : ∀ i, ∫ ω, newNews i ω * oldFactor ω ∂P = 0
  news_across : ∀ i j, i ≠ j → ∫ ω, newNews i ω * oldNews j ω ∂P = 0

namespace Model

variable {P : Measure Ω} (M : Model P Stock)

/-- Return of stock `i` in the formation period. -/
def oldReturn (i : Stock) (ω : Ω) : ℝ := M.mean i + M.beta i * M.oldFactor ω + M.oldNews i ω

/-- Return of stock `i` in the holding period. -/
def newReturn (i : Stock) (ω : Ω) : ℝ := M.mean i + M.beta i * M.newFactor ω + M.newNews i ω

/-- Profit of the strategy that weights stocks by their past return minus the average past return. -/
noncomputable def profit (ω : Ω) : ℝ :=
  average fun i => (M.newReturn i ω - average fun j => M.newReturn j ω)
    * (M.oldReturn i ω - average fun j => M.oldReturn j ω)

/-- Covariance of the factor with its own past. -/
noncomputable def factorMomentum : ℝ := ∫ ω, M.newFactor ω * M.oldFactor ω ∂P

/-- Covariance of a company's news with its own past; positive when prices react too slowly. -/
noncomputable def slowReaction (i : Stock) : ℝ := ∫ ω, M.newNews i ω * M.oldNews i ω ∂P

end Model

/-- Deviations from the average: the product form equals the mean product minus the product of means. -/
theorem average_deviations (x y : Stock → ℝ) :
    (average fun i => (x i - average x) * (y i - average y)) = (average fun i => x i * y i) - average x * average y := by
  rcases isEmpty_or_nonempty Stock with h | h
  · simp [average]
  · have n : (Fintype.card Stock : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
    simp only [average, sub_mul, mul_sub, sum_sub_distrib, ← sum_mul, ← mul_sum, sum_const, card_univ, nsmul_eq_mul]
    field_simp
    ring

variable {P : Measure Ω} [IsProbabilityMeasure P] (M : Model P Stock)

theorem oldReturn_mem (i : Stock) : MemLp (M.oldReturn i) 2 P :=
  ((memLp_const (M.mean i)).add (M.oldFactor_mem.const_mul (M.beta i))).add (M.oldNews_mem i)

theorem newReturn_mem (i : Stock) : MemLp (M.newReturn i) 2 P :=
  ((memLp_const (M.mean i)).add (M.newFactor_mem.const_mul (M.beta i))).add (M.newNews_mem i)

open Classical in
/-- Expected product of the new return of one stock and the old return of another. -/
theorem expected_product (i j : Stock) :
    ∫ ω, M.newReturn i ω * M.oldReturn j ω ∂P
      = M.mean i * M.mean j + M.beta i * M.beta j * M.factorMomentum + if i = j then M.slowReaction i else 0 := by
  have nf := M.newFactor_mem.integrable one_le_two
  have of := M.oldFactor_mem.integrable one_le_two
  have nn := (M.newNews_mem i).integrable one_le_two
  have on := (M.oldNews_mem j).integrable one_le_two
  have ff : Integrable (fun ω => M.newFactor ω * M.oldFactor ω) P := M.newFactor_mem.integrable_mul M.oldFactor_mem
  have fn : Integrable (fun ω => M.newFactor ω * M.oldNews j ω) P := M.newFactor_mem.integrable_mul (M.oldNews_mem j)
  have nf' : Integrable (fun ω => M.newNews i ω * M.oldFactor ω) P := (M.newNews_mem i).integrable_mul M.oldFactor_mem
  have nn' : Integrable (fun ω => M.newNews i ω * M.oldNews j ω) P := (M.newNews_mem i).integrable_mul (M.oldNews_mem j)
  have expand : (fun ω => M.newReturn i ω * M.oldReturn j ω) = fun ω =>
      M.mean i * M.mean j + (M.mean i * M.beta j) * M.oldFactor ω + M.mean i * M.oldNews j ω
        + (M.beta i * M.mean j) * M.newFactor ω + (M.beta i * M.beta j) * (M.newFactor ω * M.oldFactor ω)
        + M.beta i * (M.newFactor ω * M.oldNews j ω) + M.mean j * M.newNews i ω
        + M.beta j * (M.newNews i ω * M.oldFactor ω) + M.newNews i ω * M.oldNews j ω := by
    funext ω
    simp only [Model.newReturn, Model.oldReturn]
    ring
  have last : ∫ ω, M.newNews i ω * M.oldNews j ω ∂P = if i = j then M.slowReaction i else 0 := by
    split_ifs with h
    · subst h; rfl
    · exact M.news_across i j h
  rw [expand]
  rw [integral_add (by fun_prop) nn', integral_add (by fun_prop) (nf'.const_mul _),
    integral_add (by fun_prop) (nn.const_mul _), integral_add (by fun_prop) (fn.const_mul _),
    integral_add (by fun_prop) (ff.const_mul _), integral_add (by fun_prop) (nf.const_mul _),
    integral_add (by fun_prop) (on.const_mul _), integral_add (by fun_prop) (of.const_mul _)]
  simp only [integral_const_mul, integral_const, probReal_univ, one_smul, M.oldFactor_mean, M.newFactor_mean,
    M.oldNews_mean, M.newNews_mean, M.newFactor_oldNews, M.newNews_oldFactor, last, Model.factorMomentum]
  ring

open Classical in
/-- **Equation (3), exact for any number of stocks.** The expected profit is the dispersion of expected
returns, plus the dispersion of betas times the momentum of the factor, plus the slow reaction to
company news. No stock may follow the factor or another stock with a delay (see `Model`). The paper leaves out the factor `1 - 1/n`, which tends to one. -/
theorem expected_profit [Nonempty Stock] :
    ∫ ω, M.profit ω ∂P = dispersion M.mean + dispersion M.beta * M.factorMomentum
      + (1 - 1 / Fintype.card Stock) * average M.slowReaction := by
  have n : (Fintype.card Stock : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have product (i j : Stock) : Integrable (fun ω => M.newReturn i ω * M.oldReturn j ω) P :=
    (newReturn_mem M i).integrable_mul (oldReturn_mem M j)
  have rewrite_profit : M.profit = fun ω =>
      (∑ i, M.newReturn i ω * M.oldReturn i ω) / Fintype.card Stock
        - (∑ i, ∑ j, M.newReturn i ω * M.oldReturn j ω) / (Fintype.card Stock * Fintype.card Stock) := by
    funext ω
    rw [Model.profit, average_deviations]
    simp only [average, sum_mul_sum, div_mul_div_comm]
  have square (x : Stock → ℝ) : dispersion x = (∑ i, x i * x i) / Fintype.card Stock
      - (∑ i, ∑ j, x i * x j) / (Fintype.card Stock * Fintype.card Stock) := by
    have := average_deviations x x
    simp only [dispersion, sq, this]
    simp only [average, sum_mul_sum, div_mul_div_comm]
  rw [rewrite_profit, integral_sub, integral_div, integral_div, integral_finsetSum _ fun i _ => product i i,
    integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j]
  · simp only [integral_finsetSum _ fun j _ => product _ j, expected_product, ite_true, sum_add_distrib, square,
      sum_ite_eq, mem_univ, ← sum_mul, average]
    field_simp
    ring
  · exact (integrable_finsetSum _ fun i _ => product i i).div_const _
  · exact (integrable_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j).div_const _

/-- The authors' reading. If stocks do not differ in expected return and the factor has no momentum,
a positive expected profit can only come from prices that absorb company news slowly. -/
theorem profit_needs_slow_reaction [Nonempty Stock] (same_mean : dispersion M.mean = 0)
    (no_factor_momentum : M.factorMomentum = 0) (profit : 0 < ∫ ω, M.profit ω ∂P) : 0 < average M.slowReaction := by
  rw [expected_profit, same_mean, no_factor_momentum, mul_zero, zero_add, zero_add] at profit
  have one : (1 : ℝ) ≤ Fintype.card Stock := Nat.one_le_cast.mpr Fintype.card_pos
  have share : (0 : ℝ) ≤ 1 - 1 / Fintype.card Stock := by
    have := (div_le_one (by linarith)).mpr one
    linarith
  exact pos_of_mul_pos_right profit share

/-- The assumptions of the model can hold together, with all three sources at work: two coins, one for the factor and one for the news of the
first stock, and both keep their side for two periods. The second stock never moves. -/
example : ∃ (P : Measure (Bool × Bool)) (_ : IsProbabilityMeasure P) (M : Model P (Fin 2)),
    0 < dispersion M.mean ∧ 0 < dispersion M.beta ∧ 0 < M.factorMomentum ∧ 0 < average M.slowReaction := by
  let P : Measure (Bool × Bool) := (4 : ENNReal)⁻¹ • Measure.count
  let coin : Bool → ℝ := fun b => if b then 1 else -1
  have mean (f : Bool × Bool → ℝ) : ∫ ω, f ω ∂P = (f (true, true) + f (true, false) + f (false, true) + f (false, false)) / 4 := by
    simp [P, integral_smul_measure, integral_count, Fintype.sum_prod_type]
    ring
  have : IsProbabilityMeasure P := ⟨by simp [P, ENNReal.inv_mul_cancel]⟩
  have mem (f : Bool × Bool → ℝ) : MemLp f 2 P := MemLp.of_discrete
  let M : Model P (Fin 2) := {
    mean := ![1, 0]
    beta := ![1, 0]
    oldFactor := fun ω => coin ω.1
    newFactor := fun ω => coin ω.1
    oldNews := fun i ω => ![coin ω.2, 0] i
    newNews := fun i ω => ![coin ω.2, 0] i
    oldFactor_mem := mem _
    newFactor_mem := mem _
    oldNews_mem := fun _ => mem _
    newNews_mem := fun _ => mem _
    oldFactor_mean := by rw [mean]; simp [coin]
    newFactor_mean := by rw [mean]; simp [coin]
    oldNews_mean := fun i => by rw [mean]; fin_cases i <;> simp [coin]
    newNews_mean := fun i => by rw [mean]; fin_cases i <;> simp [coin]
    newFactor_oldNews := fun i => by rw [mean]; fin_cases i <;> simp [coin]
    newNews_oldFactor := fun i => by rw [mean]; fin_cases i <;> simp [coin]
    news_across := fun i j h => by rw [mean]; fin_cases i <;> fin_cases j <;> simp_all [coin] }
  refine ⟨P, inferInstance, M, ?_, ?_, ?_, ?_⟩
  · norm_num [M, dispersion, average]
  · norm_num [M, dispersion, average]
  · rw [Model.factorMomentum, mean]; norm_num [M, coin]
  · simp only [average, Model.slowReaction, mean]; norm_num [M, coin]

end Momentum
