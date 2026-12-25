module

public import Common
public import Momentum

/-!
# Jegadeesh and Titman (1993) after the sample: when momentum crashes, and what a hedge would leave

The strategy buys the stocks that did better than the average. After a fall of the market these are the stocks that move little with it, and
the ones it sells move much with it. So it is short the market without having decided so, and a rebound hits it. The first theorem says this
for every single path of the model of the paper, the second what is left on average for somebody who hedges the exposure. The third asks how
rare crashes must be, for any distribution of returns, and the fourth puts the months after the sample into it.
-/

@[expose] public section

open MeasureTheory Finset Momentum

namespace MomentumOutcome

variable {Ω Stock : Type*} [MeasurableSpace Ω] [Fintype Stock]

/-- Covariance across stocks: positive when stocks with a high `x` tend to have a high `y`. -/
noncomputable def cross (x y : Stock → ℝ) : ℝ := average fun i => (x i - average x) * (y i - average y)

theorem cross_as_sum (x y : Stock → ℝ) : cross x y = ∑ i, (x i - average x) / Fintype.card Stock * y i := by
  rw [cross, average_deviations]
  simp only [average, sub_div, sub_mul, sum_sub_distrib, sum_div, sum_mul, mul_sum]
  congr 1
  · exact sum_congr rfl fun i _ => by ring
  · exact sum_congr rfl fun i _ => sum_congr rfl fun j _ => by ring

theorem cross_comm (x y : Stock → ℝ) : cross x y = cross y x := by
  simp only [cross, mul_comm]

theorem cross_add (x y z : Stock → ℝ) : cross x (fun i => y i + z i) = cross x y + cross x z := by
  simp only [cross_as_sum, mul_add, sum_add_distrib]

theorem cross_mul (x y : Stock → ℝ) (c : ℝ) : cross x (fun i => y i * c) = cross x y * c := by
  simp only [cross_as_sum, sum_mul, mul_assoc]

theorem cross_self (x : Stock → ℝ) : cross x x = dispersion x := by
  simp only [cross, dispersion, sq]

variable {P : Measure Ω} (M : Model P Stock) (premium : ℝ)

/-- What the market earned in the formation period: what it pays on average, `premium`, and the surprise of the factor. -/
def oldMarket (ω : Ω) : ℝ := premium + M.oldFactor ω

/-- What the market earns in the holding period. -/
def newMarket (ω : Ω) : ℝ := premium + M.newFactor ω

/-- What a stock earns on average beyond the premium for its beta. -/
def alpha (i : Stock) : ℝ := M.mean i - M.beta i * premium

/-- The beta of the strategy in the holding period. It depends on past returns and on the betas of the stocks only, so somebody who knows
the betas knows it before they trade. -/
noncomputable def exposure (ω : Ω) : ℝ := cross M.beta fun i => M.oldReturn i ω

/-- The part of the profit that has nothing to do with the market: past returns against what the stocks earn beyond their betas. -/
noncomputable def picking (ω : Ω) : ℝ := cross (fun i => M.oldReturn i ω) fun i => alpha M premium i + M.newNews i ω

/-- **When momentum crashes.** On every path, whatever the probabilities are:

1. the beta of the strategy is the spread of the betas times the past return of the market, plus what alphas and past company news add if
   they are related to the betas;
2. the profit is that beta times the new return of the market, plus the picking of stocks;
3. if alphas and past news are not related to the betas, the market part is a loss exactly when the market turns, and its size is the spread
   of the betas times the past move times the new one.

So a rebound after a deep fall hits hardest. The rule is symmetric: a fall after a long rise hurts as much. Betas are fixed here; in a real
crash those of the losers rise, which the theorem does not cover. `premium` may be any number. -/
theorem market_part_loses_when_the_market_turns (ω : Ω) :
    exposure M ω = dispersion M.beta * oldMarket M premium ω + cross M.beta (alpha M premium) + cross M.beta (fun i => M.oldNews i ω)
      ∧ M.profit ω = exposure M ω * newMarket M premium ω + picking M premium ω
      ∧ (cross M.beta (alpha M premium) = 0 → cross M.beta (fun i => M.oldNews i ω) = 0 → 0 < dispersion M.beta →
        exposure M ω * newMarket M premium ω = dispersion M.beta * (oldMarket M premium ω * newMarket M premium ω)
          ∧ (exposure M ω * newMarket M premium ω < 0 ↔ oldMarket M premium ω * newMarket M premium ω < 0)) := by
  have old : (fun i => M.oldReturn i ω) = fun i => alpha M premium i + M.beta i * oldMarket M premium ω + M.oldNews i ω := by
    funext i; simp only [Model.oldReturn, alpha, oldMarket]; ring
  have new : (fun i => M.newReturn i ω) = fun i => M.beta i * newMarket M premium ω + (alpha M premium i + M.newNews i ω) := by
    funext i; simp only [Model.newReturn, alpha, newMarket]; ring
  have beta : exposure M ω = dispersion M.beta * oldMarket M premium ω + cross M.beta (alpha M premium)
      + cross M.beta (fun i => M.oldNews i ω) := by
    rw [exposure, old, cross_add _ (fun i => alpha M premium i + M.beta i * oldMarket M premium ω), cross_add, cross_mul, cross_self]
    ring
  refine ⟨beta, ?_, fun no_alpha no_news spread => ?_⟩
  · have : M.profit ω = cross (fun i => M.oldReturn i ω) (fun i => M.newReturn i ω) := by rw [cross_comm]; rfl
    rw [this, new, cross_add, cross_mul, cross_comm _ M.beta]
    rfl
  · have part : exposure M ω * newMarket M premium ω = dispersion M.beta * (oldMarket M premium ω * newMarket M premium ω) := by
      rw [beta, no_alpha, no_news]; ring
    exact ⟨part, by rw [part, ← mul_zero (dispersion M.beta), mul_lt_mul_iff_right₀ spread]; simp⟩

/-- **What the hedge costs and what it leaves.** Somebody knows the betas and sells `exposure` units of the market, on average over all paths:

1. they give up the spread of the betas times (the squared premium plus the momentum of the factor), and what alphas add if they are related
   to the betas;
2. they keep what stocks earn beyond their betas and the slow reaction to company news;
3. if beta explains all differences in expected returns, the hedged strategy earns something exactly when prices absorb company news slowly.

So the hedge removes the crash of the first theorem, and what is left is a cleaner test of the story of slow news than the raw profit. As in
`expected_profit`, no stock may follow the market or another stock with a delay. Betas are known and fixed, which real ones are not. -/
theorem hedge_leaves_slow_news [IsProbabilityMeasure P] [Nonempty Stock] :
    ∫ ω, exposure M ω * newMarket M premium ω ∂P
        = dispersion M.beta * (premium ^ 2 + M.factorMomentum) + premium * cross M.beta (alpha M premium)
      ∧ ∫ ω, (M.profit ω - exposure M ω * newMarket M premium ω) ∂P
        = cross M.mean (alpha M premium) + (1 - 1 / Fintype.card Stock) * average M.slowReaction
      ∧ ((∀ i j, alpha M premium i = alpha M premium j) → 2 ≤ Fintype.card Stock →
        (0 < ∫ ω, (M.profit ω - exposure M ω * newMarket M premium ω) ∂P ↔ 0 < average M.slowReaction)) := by
  have of := M.oldFactor_mem.integrable one_le_two
  have nf := M.newFactor_mem.integrable one_le_two
  have ff : Integrable (fun ω => M.newFactor ω * M.oldFactor ω) P := M.newFactor_mem.integrable_mul M.oldFactor_mem
  have on (i : Stock) := (M.oldNews_mem i).integrable one_le_two
  have fn (i : Stock) : Integrable (fun ω => M.newFactor ω * M.oldNews i ω) P := M.newFactor_mem.integrable_mul (M.oldNews_mem i)
  set d := dispersion M.beta
  set c := d * premium + cross M.beta (alpha M premium)
  let w : Stock → ℝ := fun i => (M.beta i - average M.beta) / Fintype.card Stock
  have expand : (fun ω => exposure M ω * newMarket M premium ω) = fun ω =>
      c * premium + c * M.newFactor ω + d * premium * M.oldFactor ω + d * (M.newFactor ω * M.oldFactor ω)
        + ∑ i, (w i * premium * M.oldNews i ω + w i * (M.newFactor ω * M.oldNews i ω)) := by
    funext ω
    rw [(market_part_loses_when_the_market_turns M premium ω).1, cross_as_sum M.beta (fun i => M.oldNews i ω)]
    have : ∑ i, (w i * premium * M.oldNews i ω + w i * (M.newFactor ω * M.oldNews i ω))
        = (∑ i, w i * M.oldNews i ω) * (premium + M.newFactor ω) := by
      rw [sum_mul]; exact sum_congr rfl fun i _ => by ring
    rw [this]
    simp only [oldMarket, newMarket, c, w]
    ring
  have each (i : Stock) : Integrable (fun ω => w i * premium * M.oldNews i ω + w i * (M.newFactor ω * M.oldNews i ω)) P :=
    ((on i).const_mul _).add ((fn i).const_mul _)
  have news : Integrable (fun ω => ∑ i, (w i * premium * M.oldNews i ω + w i * (M.newFactor ω * M.oldNews i ω))) P :=
    integrable_finsetSum _ fun i _ => each i
  have rest : Integrable (fun ω => c * premium + c * M.newFactor ω + d * premium * M.oldFactor ω + d * (M.newFactor ω * M.oldFactor ω)) P := by
    fun_prop
  have hedge_int : Integrable (fun ω => exposure M ω * newMarket M premium ω) P := by rw [expand]; exact rest.add news
  have given_up : ∫ ω, exposure M ω * newMarket M premium ω ∂P
      = d * (premium ^ 2 + M.factorMomentum) + premium * cross M.beta (alpha M premium) := by
    have none : ∫ ω, ∑ i, (w i * premium * M.oldNews i ω + w i * (M.newFactor ω * M.oldNews i ω)) ∂P = 0 := by
      rw [integral_finsetSum _ fun i _ => each i]
      refine sum_eq_zero fun i _ => ?_
      rw [integral_add ((on i).const_mul _) ((fn i).const_mul _), integral_const_mul, integral_const_mul, M.oldNews_mean, M.newFactor_oldNews]
      ring
    rw [expand, integral_add rest news, none, integral_add (by fun_prop) (ff.const_mul _), integral_add (by fun_prop) (of.const_mul _),
      integral_add (by fun_prop) (nf.const_mul _)]
    simp only [integral_const_mul, integral_const, probReal_univ, one_smul, M.oldFactor_mean, M.newFactor_mean, Model.factorMomentum, c]
    ring
  have profit_int : Integrable M.profit P := by
    have dev (r : Stock → Ω → ℝ) (mem : ∀ i, MemLp (r i) 2 P) (i : Stock) : MemLp (fun ω => r i ω - average fun j => r j ω) 2 P := by
      refine (mem i).sub ?_
      simp only [average, div_eq_mul_inv]
      exact (memLp_finsetSum _ fun j _ => mem j).mul_const _
    exact (integrable_finsetSum _ fun i _ =>
      (dev _ (newReturn_mem M) i).integrable_mul (dev _ (oldReturn_mem M) i)).div_const _
  have means : dispersion M.mean = cross M.mean (alpha M premium) + premium * cross M.beta (alpha M premium) + d * premium ^ 2 := by
    have split : M.mean = fun i => alpha M premium i + M.beta i * premium := by funext i; simp [alpha]
    have one : cross M.mean M.mean = cross M.mean (alpha M premium) + cross M.beta M.mean * premium := by
      conv_lhs => rw [split, ← split]
      conv_lhs => arg 2; rw [split]
      rw [cross_add, cross_mul, cross_comm _ M.beta]
    have two : cross M.beta M.mean = cross M.beta (alpha M premium) + d * premium := by
      conv_lhs => rw [split]
      rw [cross_add, cross_mul, cross_self]
    rw [← cross_self, one, two]
    ring
  have kept : ∫ ω, (M.profit ω - exposure M ω * newMarket M premium ω) ∂P
      = cross M.mean (alpha M premium) + (1 - 1 / Fintype.card Stock) * average M.slowReaction := by
    rw [integral_sub profit_int hedge_int, given_up, expected_profit, means]
    ring
  refine ⟨given_up, kept, fun same two => ?_⟩
  have flat : cross M.mean (alpha M premium) = 0 := by
    obtain ⟨i₀⟩ := ‹Nonempty Stock›
    have constant : alpha M premium = fun _ => alpha M premium i₀ := funext fun i => same i i₀
    generalize alpha M premium i₀ = a at constant
    simp [cross, constant, average]
  have more : (0 : ℝ) < 1 - 1 / Fintype.card Stock := by
    have : (2 : ℝ) ≤ Fintype.card Stock := by exact_mod_cast two
    rw [sub_pos, div_lt_one (by linarith)]
    linarith
  rw [kept, flat, zero_add, mul_pos_iff_of_pos_left more]

/-- Average of a bet that earns `calm` in most months and loses `crash` in the share `p` of all months. -/
def bet (calm crash p : ℝ) : ℝ := (1 - p) * calm - p * crash

/-- **How rare crashes must be**, for any return and any choice of months that are called crashes: if those months lose `crash` on average and
the others earn `calm` on average, the average over all is that of the simple bet, and it is positive exactly when the chance of a crash is
below `calm / (calm + crash)`. Within the two groups the months may swing as they like. -/
theorem pays_iff_crashes_are_rare [IsProbabilityMeasure P] {gain : Ω → ℝ} (gain_int : Integrable gain P) {crashes : Set Ω}
    (event : MeasurableSet crashes) {calm crash : ℝ} (inside : ∫ ω in crashes, gain ω ∂P = P.real crashes * -crash)
    (outside : ∫ ω in crashesᶜ, gain ω ∂P = P.real crashesᶜ * calm) (positive : 0 < calm + crash) :
    ∫ ω, gain ω ∂P = bet calm crash (P.real crashes) ∧ (0 < ∫ ω, gain ω ∂P ↔ P.real crashes < calm / (calm + crash)) := by
  have all : ∫ ω, gain ω ∂P = bet calm crash (P.real crashes) := by
    rw [← integral_add_compl event gain_int, inside, outside, probReal_compl_eq_one_sub event, bet]
    ring
  refine ⟨all, ?_⟩
  rw [all, lt_div_iff₀ positive, bet]
  constructor <;> intro h <;> linarith

-- measured: without_crashes[Months = Without January 2001 and March to May 2009][Winners minus losers %]
/-- Average of all months after the sample but four, in percent. The four were picked after they were seen. -/
noncomputable def calmMonths : ℝ := 1.04304
-- measured: without_crashes[Months = Without January 2001 and March to May 2009][t]
noncomputable def calmT : ℝ := 3.07283
-- measured: without_crashes[Months = Without January 2001 and March to May 2009][Number]
noncomputable def calmNumber : ℝ := 438
-- measured: without_crashes[Months = All months after the sample][Winners minus losers %]
noncomputable def allMonths : ℝ := 0.700271
-- measured: without_crashes[Months = All months after the sample][t]
noncomputable def allT : ℝ := 1.88454
-- measured: without_crashes[Months = All months after the sample][Number]
noncomputable def allNumber : ℝ := 442
/-- Average loss in the four months that were left out. It is not measured separately: it follows from the two averages. -/
noncomputable def crash : ℝ := (calmNumber * calmMonths - allNumber * allMonths) / 4

/-- **The months after the sample.** The four months lost between 36% and 37% on average. If the other months keep their average, twelve crashes
of this size in 442 months still leave something before costs, and thirteen do not; four were seen.

The rest says how four months push the t-value from 3.1 down to 1.9. `all` and `calm` are the noise per month behind the two t-values, 7.8% and
7.1%. It is not the plain standard deviation of a month: the standard errors of this library also allow for months that are related. With the
average of the calm months and the noise of all months the t-value would be above 2.8; with the average of all months and the noise of the calm
ones it would stay below 2.1. So the four months hurt mostly through the average and only a little through the noise. -/
theorem months_after_the_sample :
    (36 < crash ∧ crash < 37)
      ∧ (0 < bet calmMonths crash (12 / allNumber) ∧ bet calmMonths crash (13 / allNumber) < 0)
      ∧ ∀ all calm : ℝ, 0 < all → 0 < calm → Common.expectedT allMonths all allNumber = allT →
        Common.expectedT calmMonths calm calmNumber = calmT →
        (7.8 < all ∧ all < 7.85) ∧ (7.1 < calm ∧ calm < 7.15)
          ∧ 2.8 < Common.expectedT calmMonths all allNumber ∧ Common.expectedT allMonths calm allNumber < 2.1 := by
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, fun all calm all_pos calm_pos all_t calm_t => ?_⟩
  · norm_num [crash, calmMonths, allMonths, allNumber, calmNumber]
  · norm_num [crash, calmMonths, allMonths, allNumber, calmNumber]
  · norm_num [bet, crash, calmMonths, allMonths, allNumber, calmNumber]
  · norm_num [bet, crash, calmMonths, allMonths, allNumber, calmNumber]
  have a₁ : (21.02 : ℝ) < √442 := Real.lt_sqrt_of_sq_lt (by norm_num)
  have a₂ : √442 < (21.03 : ℝ) := (Real.sqrt_lt' (by norm_num)).2 (by norm_num)
  have c₁ : (20.92 : ℝ) < √438 := Real.lt_sqrt_of_sq_lt (by norm_num)
  have c₂ : √438 < (20.93 : ℝ) := (Real.sqrt_lt' (by norm_num)).2 (by norm_num)
  have all_eq : 0.700271 * √442 = 1.88454 * all := by
    rw [Common.expectedT, allMonths, allNumber, allT, div_div_eq_mul_div, div_eq_iff all_pos.ne'] at all_t
    exact all_t
  have calm_eq : 1.04304 * √438 = 3.07283 * calm := by
    rw [Common.expectedT, calmMonths, calmNumber, calmT, div_div_eq_mul_div, div_eq_iff calm_pos.ne'] at calm_t
    exact calm_t
  have h₁ : 7.8 < all := by linarith
  have h₂ : all < 7.85 := by linarith
  have h₃ : 7.1 < calm := by linarith
  have h₄ : calm < 7.15 := by linarith
  refine ⟨⟨h₁, h₂⟩, ⟨h₃, h₄⟩, ?_, ?_⟩
  · rw [Common.expectedT, calmMonths, allNumber, div_div_eq_mul_div, lt_div_iff₀ all_pos]
    linarith
  · rw [Common.expectedT, allMonths, allNumber, div_div_eq_mul_div, div_lt_iff₀ calm_pos]
    linarith

end MomentumOutcome
