module

public import Common
public import Mathlib.MeasureTheory.Function.L2Space
public import Mathlib.MeasureTheory.Function.ConditionalExpectation.PullOut
public import Mathlib.Probability.UniformOn

/-!
# De Bondt and Thaler (1985): when do past losers beat past winners?

The paper compares two hypotheses (p. 795-796). In an efficient market nothing known at the sort predicts a return
beyond the market. If people overreact, prices move too far on news and come back later, so that (1) extreme movements
are followed by movements in the opposite direction, and (2) the more extreme the first, the greater the second.

* `contrarian_profit`: whatever the rule of choice, its expected profit is the risk premium of the stocks chosen plus
  a fixed share of what they had lost against each other.
* `profit_needs_overreaction`: the inference of the paper, with the assumption it rests on.
* `more_extreme_more_reversal`: hypothesis (2).
* `coins`: a market of two fair coins meets every assumption.
-/

@[expose] public section

open MeasureTheory Finset

namespace LongTermReversal

variable {Ω Stock : Type*} [mΩ : MeasurableSpace Ω] [Fintype Stock]

/-- Two consecutive periods of several years. Returns are measured against the market, as in the paper. -/
structure Market (P : Measure Ω) (Stock : Type*) [Fintype Stock] where
  /-- Everything known at the sort. -/
  past : MeasurableSpace Ω
  past_le : past ≤ mΩ
  /-- News about the value of a company before the sort. -/
  news : Stock → Ω → ℝ
  /-- Everything after the sort that nobody could know. -/
  laterNews : Stock → Ω → ℝ
  /-- What a stock is expected to earn after the sort for its risk. It may depend on what happened before. -/
  premium : Stock → Ω → ℝ
  /-- Prices move by `1 + overreaction` for each unit of news. Zero in an efficient market, negative if people react
  too little. -/
  overreaction : ℝ
  /-- The share of the error that is corrected after the sort. -/
  corrected : ℝ
  news_known : ∀ i, StronglyMeasurable[past] (news i)
  premium_known : ∀ i, StronglyMeasurable[past] (premium i)
  news_mem : ∀ i, MemLp (news i) 2 P
  premium_mem : ∀ i, MemLp (premium i) 2 P
  laterNews_mem : ∀ i, MemLp (laterNews i) 2 P
  /-- Later news is a surprise. -/
  surprise : ∀ i, P[laterNews i | past] =ᵐ[P] 0
  /-- Prices move in the direction of the news. -/
  right_direction : 0 < 1 + overreaction
  corrected_pos : 0 < corrected

namespace Market

variable {P : Measure Ω} (M : Market P Stock)

/-- Return before the sort: the news and the error of the price. -/
def pastReturn (i : Stock) (ω : Ω) : ℝ := (1 + M.overreaction) * M.news i ω

/-- Return after the sort: the premium, new surprises, and the correction of the error. -/
def laterReturn (i : Stock) (ω : Ω) : ℝ :=
  M.premium i ω + M.laterNews i ω - M.corrected * (M.overreaction * M.news i ω)

/-- The share of a past return that comes back. -/
noncomputable def comesBack : ℝ := M.corrected * M.overreaction / (1 + M.overreaction)

/-- A portfolio chosen at the sort: positive weights are bought, negative ones sold. Tenths, 35 stocks on each side and
weights by company size are examples. -/
structure Choice where
  weight : Stock → Ω → ℝ
  known : ∀ i, StronglyMeasurable[M.past] (weight i)
  mem : ∀ i, MemLp (weight i) 2 P

namespace Choice

variable {M} (c : M.Choice)

/-- Expected return after the sort. -/
noncomputable def profit : ℝ := ∫ ω, ∑ i, c.weight i ω * M.laterReturn i ω ∂P

/-- Expected return for risk. -/
noncomputable def riskPremium : ℝ := ∫ ω, ∑ i, c.weight i ω * M.premium i ω ∂P

/-- How much the stocks sold had earned more than the stocks bought before the sort. -/
noncomputable def pastGap : ℝ := -∫ ω, ∑ i, c.weight i ω * M.pastReturn i ω ∂P

end Choice

end Market

variable {P : Measure Ω} [IsProbabilityMeasure P] {M : Market P Stock}

/-- Nothing chosen at the sort can earn from later surprises. -/
theorem surprise_pays_nothing (c : M.Choice) (i : Stock) : ∫ ω, c.weight i ω * M.laterNews i ω ∂P = 0 := by
  have product : Integrable (c.weight i * M.laterNews i) P := (c.mem i).integrable_mul (M.laterNews_mem i)
  have pulled := condExp_mul_of_stronglyMeasurable_left (c.known i) product
    ((M.laterNews_mem i).integrable one_le_two)
  have zero : P[c.weight i * M.laterNews i | M.past] =ᵐ[P] 0 := by
    filter_upwards [pulled, M.surprise i] with ω h s
    rw [h, Pi.mul_apply, s, Pi.zero_apply, mul_zero]
  calc ∫ ω, c.weight i ω * M.laterNews i ω ∂P = ∫ ω, (P[c.weight i * M.laterNews i | M.past]) ω ∂P :=
        (integral_condExp M.past_le).symm
    _ = 0 := by rw [integral_congr_ae zero]; simp

/-- **Where a bet on past losers earns.** For every rule that uses only the past, the expected profit is the premium for
risk of the stocks chosen, plus the past gap between winners and losers times the share of it that comes back. -/
theorem contrarian_profit (c : M.Choice) : c.profit = c.riskPremium + M.comesBack * c.pastGap := by
  have direction : 1 + M.overreaction ≠ 0 := M.right_direction.ne'
  have premium (i : Stock) : Integrable (fun ω => c.weight i ω * M.premium i ω) P :=
    (c.mem i).integrable_mul (M.premium_mem i)
  have later (i : Stock) : Integrable (fun ω => c.weight i ω * M.laterNews i ω) P :=
    (c.mem i).integrable_mul (M.laterNews_mem i)
  have old (i : Stock) : Integrable (fun ω => c.weight i ω * M.pastReturn i ω) P :=
    (c.mem i).integrable_mul ((M.news_mem i).const_mul _)
  have split (i : Stock) : ∫ ω, c.weight i ω * M.laterReturn i ω ∂P
      = ∫ ω, c.weight i ω * M.premium i ω ∂P - M.comesBack * ∫ ω, c.weight i ω * M.pastReturn i ω ∂P := by
    have expand : (fun ω => c.weight i ω * M.laterReturn i ω) = fun ω =>
        c.weight i ω * M.premium i ω + c.weight i ω * M.laterNews i ω
          - M.comesBack * (c.weight i ω * M.pastReturn i ω) := by
      funext ω
      simp only [Market.laterReturn, Market.pastReturn, Market.comesBack]
      field_simp
    have known : Integrable (fun ω => c.weight i ω * M.premium i ω + c.weight i ω * M.laterNews i ω) P :=
      (premium i).add (later i)
    rw [expand, integral_sub known ((old i).const_mul _), integral_add (premium i) (later i),
      surprise_pays_nothing, add_zero, integral_const_mul]
  have whole (i : Stock) : Integrable (fun ω => c.weight i ω * M.laterReturn i ω) P :=
    (c.mem i).integrable_mul (((M.premium_mem i).add (M.laterNews_mem i)).sub (((M.news_mem i).const_mul _).const_mul _))
  simp only [Market.Choice.profit, Market.Choice.riskPremium, Market.Choice.pastGap]
  rw [integral_finsetSum _ fun i _ => whole i, integral_finsetSum _ fun i _ => premium i,
    integral_finsetSum _ fun i _ => old i]
  simp only [split, sum_sub_distrib, ← mul_sum]
  ring

omit [IsProbabilityMeasure P] in
/-- A share of past returns comes back exactly when people overreact. -/
theorem comesBack_pos_iff : 0 < M.comesBack ↔ 0 < M.overreaction := by
  rw [Market.comesBack, div_pos_iff_of_pos_right M.right_direction, mul_pos_iff_of_pos_left M.corrected_pos]

/-- **The inference of the paper.** If the rule buys losers and sells winners, and the losers carry no higher premium
for risk, then a profit means that prices overreacted. The paper supports the second condition with market betas of
1.026 for losers and 1.369 for winners (p. 801). Without it a profit proves nothing. -/
theorem profit_needs_overreaction (c : M.Choice) (losers_bought : 0 ≤ c.pastGap) (no_extra_risk : c.riskPremium ≤ 0)
    (profit : 0 < c.profit) : 0 < M.overreaction := by
  rw [contrarian_profit] at profit
  exact comesBack_pos_iff.mp (pos_of_mul_pos_left (by linarith) losers_bought)

/-- **Hypothesis (2).** If people overreact, then of two rules with the same premium for risk the one whose losers and
winners lie further apart before the sort earns more after it. -/
theorem more_extreme_more_reversal (overreact : 0 < M.overreaction) (extreme mild : M.Choice)
    (same_risk : extreme.riskPremium = mild.riskPremium) (further : mild.pastGap < extreme.pastGap) :
    mild.profit < extreme.profit := by
  rw [contrarian_profit, contrarian_profit, same_risk]
  have := mul_lt_mul_of_pos_left further (comesBack_pos_iff.mpr overreact)
  linarith

/-! ### The assumptions are possible together -/

instance : IsProbabilityMeasure (ProbabilityTheory.uniformOn (Set.univ : Set Bool)) :=
  ProbabilityTheory.instIsProbabilityMeasure_uniformOn_univ

/-- One stock whose news before the sort is a fair coin. The price moves twice as far as the news and the whole error is
corrected; nothing else happens later. -/
noncomputable def coins : Market (ProbabilityTheory.uniformOn (Set.univ : Set Bool)) Unit where
  past := ⊤
  past_le := le_rfl
  news := fun _ ω => if ω then 1 else -1
  laterNews := 0
  premium := 0
  overreaction := 1
  corrected := 1
  news_known := fun _ => (measurable_of_finite _).stronglyMeasurable
  premium_known := fun _ => stronglyMeasurable_zero
  news_mem := fun _ => MemLp.of_discrete
  premium_mem := fun _ => MemLp.zero
  laterNews_mem := fun _ => MemLp.zero
  surprise := fun _ => by simp
  right_direction := by norm_num
  corrected_pos := one_pos

/-- Buy the stock after bad news, sell it after good news. -/
noncomputable def contrarian : coins.Choice where
  weight := fun _ ω => if ω then -1 else 1
  known := fun _ => show StronglyMeasurable[⊤] _ from (measurable_of_finite _).stronglyMeasurable
  mem := fun _ => MemLp.of_discrete

/-- In this market the bet earns half of the past gap, and the conditions of the theorems hold. -/
theorem contrarian_earns_half : contrarian.pastGap = 2 ∧ contrarian.riskPremium = 0 ∧ contrarian.profit = 1 := by
  have each : (fun ω => ∑ i, contrarian.weight i ω * coins.pastReturn i ω) = fun _ => (-2 : ℝ) := by
    funext ω
    cases ω <;> norm_num [contrarian, coins, Market.pastReturn]
  have gap : contrarian.pastGap = 2 := by
    rw [Market.Choice.pastGap, each, integral_const, probReal_univ]
    norm_num
  have risk : contrarian.riskPremium = 0 := by simp [Market.Choice.riskPremium, coins]
  refine ⟨gap, risk, ?_⟩
  rw [contrarian_profit, gap, risk]
  norm_num [Market.comesBack, coins]

/-- Hypothesis (2) is not empty either: next to doing nothing, the bet is the more extreme choice with the same risk. -/
example : ∃ mild : coins.Choice, contrarian.riskPremium = mild.riskPremium ∧ mild.pastGap < contrarian.pastGap := by
  refine ⟨⟨0, fun _ => stronglyMeasurable_zero, fun _ => MemLp.zero⟩, ?_, ?_⟩
  · rw [contrarian_earns_half.2.1]
    simp [Market.Choice.riskPremium]
  · rw [contrarian_earns_half.1]
    norm_num [Market.Choice.pastGap]

end LongTermReversal
