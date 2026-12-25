module

public import Common

/-!
# Where a rule that sells winners gets its money

Most strategies of the catalogue rank contracts by a past return and then either follow it or bet against it. Sections 3.9 and 10.3 of the book give
the simplest case: hold each contract in proportion to minus the distance of its past return from the average. Lo and MacKinlay (1990) split its
expected profit into three parts. The proof is repeated here for any number of contracts and any returns with a finite variance; nothing else is
assumed about their distribution, and the contracts need not be independent of each other. The size of the whole position is not rescaled, as in Lo
and MacKinlay; the book scales it to one unit of money each time.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Finset

namespace TradingStrategies

variable {ι : Type*} [Fintype ι]

/-- The average over all contracts. -/
noncomputable def average (x : ι → ℝ) : ℝ := (∑ i, x i) / Fintype.card ι

/-- What a holder of `-(past return - average) / n` in each contract earns in the period after it. -/
noncomputable def reversal {Ω : Type*} (past later : ι → Ω → ℝ) (ω : Ω) : ℝ :=
  -average fun i => (past i ω - average fun j => past j ω) * later i ω

theorem average_mul_centred [Nonempty ι] (a b : ι → ℝ) :
    average (fun i => (a i - average a) * (b i - average b)) = average (fun i => a i * b i) - average a * average b := by
  have card : (Fintype.card ι : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have expand : ∑ i, (a i - average a) * (b i - average b)
      = ∑ i, a i * b i - average b * ∑ i, a i - average a * ∑ i, b i + Fintype.card ι * (average a * average b) := by
    simp only [sub_mul, mul_sub, sum_sub_distrib, ← sum_mul, ← mul_sum, sum_const, card_univ, nsmul_eq_mul]
    ring
  unfold average at *
  rw [expand]
  field_simp
  ring

/-- The profit of one period, before any expectation is taken: the product of the averages, less the average over the contracts of past return times
later return. -/
theorem reversal_eq [Nonempty ι] {Ω : Type*} (past later : ι → Ω → ℝ) (ω : Ω) :
    reversal past later ω = (average fun i => past i ω) * (average fun i => later i ω) - average fun i => past i ω * later i ω := by
  have card : (Fintype.card ι : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  unfold reversal average
  simp only [sub_mul, sum_sub_distrib, ← mul_sum]
  field_simp
  ring

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] [Nonempty ι]

/-- **Three sources.** The expected profit of betting against the past return is what the average of all contracts carries over to the next period,
less what each contract carries over by itself, less the covariance, across contracts, of their average returns before and after. If every contract
keeps its average, this last part is the variance of the averages across contracts (`without_memory`). -/
theorem three_sources (past later : ι → Ω → ℝ) (hp : ∀ i, MemLp (past i) 2 μ) (hl : ∀ i, MemLp (later i) 2 μ) :
    ∫ ω, reversal past later ω ∂μ
      = cov[fun ω => average fun i => past i ω, fun ω => average fun i => later i ω; μ] - (average fun i => cov[past i, later i; μ])
        - average fun i => ((∫ ω, past i ω ∂μ) - average fun j => ∫ ω, past j ω ∂μ) * ((∫ ω, later i ω ∂μ) - average fun j => ∫ ω, later j ω ∂μ) := by
  have mean (x : ι → Ω → ℝ) (hx : ∀ i, MemLp (x i) 2 μ) : MemLp (fun ω => average fun i => x i ω) 2 μ := by
    unfold average
    simp only [div_eq_mul_inv]
    exact (memLp_finsetSum univ fun i _ => hx i).mul_const _
  have expected (x : ι → Ω → ℝ) (hx : ∀ i, Integrable (x i) μ) : ∫ ω, (average fun i => x i ω) ∂μ = average fun i => ∫ ω, x i ω ∂μ := by
    unfold average
    rw [integral_div, integral_finsetSum _ fun i _ => hx i]
  have products (i : ι) : Integrable (fun ω => past i ω * later i ω) μ := (hp i).integrable_mul (hl i)
  have average_product : Integrable (fun ω => average fun i => past i ω * later i ω) μ := by
    unfold average
    exact (integrable_finsetSum univ fun i _ => products i).div_const _
  have split : ∫ ω, reversal past later ω ∂μ = (∫ ω, (average fun i => past i ω) * (average fun i => later i ω) ∂μ)
      - ∫ ω, (average fun i => past i ω * later i ω) ∂μ := by
    simp only [reversal_eq]
    exact integral_sub ((mean past hp).integrable_mul (mean later hl)) average_product
  rw [split, expected _ products,
    average_mul_centred (fun i => ∫ ω, past i ω ∂μ) (fun i => ∫ ω, later i ω ∂μ), covariance_eq_sub (mean past hp) (mean later hl),
    expected past fun i => (hp i).integrable (by norm_num), expected later fun i => (hl i).integrable (by norm_num)]
  have own : (average fun i => cov[past i, later i; μ])
      = (average fun i => ∫ ω, past i ω * later i ω ∂μ) - average fun i => (∫ ω, past i ω ∂μ) * ∫ ω, later i ω ∂μ := by
    unfold average
    rw [← sub_div, ← sum_sub_distrib]
    congr 1
    exact sum_congr rfl fun i _ => covariance_eq_sub (hp i) (hl i)
  rw [own]
  simp only [Pi.mul_apply]
  ring

/-- **Following needs no memory, betting against does.** If no return says anything about a later one and every contract keeps its own average,
betting against the past loses the variance of these averages across contracts, and following it earns as much. -/
theorem without_memory (past later : ι → Ω → ℝ) (hp : ∀ i, MemLp (past i) 2 μ) (hl : ∀ i, MemLp (later i) 2 μ)
    (all : cov[fun ω => average fun i => past i ω, fun ω => average fun i => later i ω; μ] = 0) (own : ∀ i, cov[past i, later i; μ] = 0)
    (steady : ∀ i, ∫ ω, later i ω ∂μ = ∫ ω, past i ω ∂μ) :
    ∫ ω, reversal past later ω ∂μ = -average fun i => ((∫ ω, past i ω ∂μ) - average fun j => ∫ ω, past j ω ∂μ) ^ 2 := by
  rw [three_sources past later hp hl, all]
  simp only [own, steady, average, sum_const_zero, zero_div, sub_zero, zero_sub, sq]

/-- **A rule and its mirror image.** A catalogue holds both the rule and its opposite. After the same cost, which is not negative, at
most one of them earns, and both lose exactly when what the rule earns or loses before costs is smaller than the cost. -/
theorem rule_and_its_opposite (earned cost : ℝ) (paid : 0 ≤ cost) :
    ¬(0 < earned - cost ∧ 0 < -earned - cost) ∧ ((earned - cost < 0 ∧ -earned - cost < 0) ↔ |earned| < cost) := by
  refine ⟨fun ⟨one, two⟩ => by linarith, ?_⟩
  rw [abs_lt]
  constructor <;> rintro ⟨one, two⟩ <;> constructor <;> linarith

end TradingStrategies
