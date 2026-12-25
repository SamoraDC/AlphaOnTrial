module

public import Common
public import Mathlib.Topology.Order.IntermediateValue

/-!
# Budish, Cramton and Shim (2015), section VI: why the prize for speed does not go away

One asset, one public signal of its value, seen by everybody at the same time. The signal jumps. A firm with a resting order must cancel it,
the others try to trade with it first, and the exchange takes one message after the other. So public news makes a resting order lose.

The first two theorems are the paper's Propositions 1, 3 and 5. The last one is about the trade itself: how large a gap must be to pay for the orders.
-/

@[expose] public section

open MeasureTheory Set

namespace MechanicalArbitrage

/-- What all firms together can take from stale orders per unit of time, the paper's `λ_jump · Pr(J > s/2) · E(J - s/2 | J > s/2)`. The size of a jump
has the distribution `law`, jumps occur at the rate `jumps`, and `half` is half of the spread. -/
noncomputable def prize (law : Measure ℝ) (jumps half : ℝ) : ℝ := jumps * ∫ j in Ioi half, (j - half) ∂law

/-- Equation (1): the firm with the resting orders earns `half` from every investor and comes too late in `n - 1` of `n` races. -/
noncomputable def providerProfit (law : Measure ℝ) (jumps investors half n : ℝ) : ℝ :=
  investors * half - prize law jumps half * ((n - 1) / n)

/-- Equation (2): every other firm wins one race in `n`. -/
noncomputable def sniperProfit (law : Measure ℝ) (jumps half n : ℝ) : ℝ := prize law jumps half * (1 / n)

/-- The part of the prize that belongs to one jump, written as an integral over all jumps. -/
theorem rent_eq (law : Measure ℝ) (half : ℝ) : ∫ j in Ioi half, (j - half) ∂law = ∫ j, max (j - half) 0 ∂law := by
  rw [← integral_indicator measurableSet_Ioi]
  refine integral_congr_ae (Filter.Eventually.of_forall fun j => ?_)
  by_cases h : half < j
  · simp [indicator_of_mem (mem_Ioi.2 h), h.le]
  · simp [not_lt.1 h]

section Prize

variable {law : Measure ℝ} [IsProbabilityMeasure law] (known : Integrable (fun j => j) law)
include known

theorem rent_integrable (half : ℝ) : Integrable (fun j => max (j - half) 0) law :=
  (known.sub (integrable_const half)).pos_part

/-- A wider spread leaves less to take, but the loss is never more than the difference between the two half-spreads: the prize falls continuously. -/
theorem rent_close {x y : ℝ} (order : x ≤ y) :
    0 ≤ (∫ j, max (j - x) 0 ∂law) - ∫ j, max (j - y) 0 ∂law ∧ (∫ j, max (j - x) 0 ∂law) - ∫ j, max (j - y) 0 ∂law ≤ y - x := by
  rw [← integral_sub (rent_integrable known x) (rent_integrable known y)]
  have both : Integrable (fun j => max (j - x) 0 - max (j - y) 0) law := (rent_integrable known x).sub (rent_integrable known y)
  constructor
  · exact integral_nonneg fun j => sub_nonneg.2 (max_le_max (by linarith) le_rfl)
  · calc ∫ j, (max (j - x) 0 - max (j - y) 0) ∂law ≤ ∫ _, (y - x) ∂law :=
          integral_mono both (integrable_const _) fun j => by
            rcases max_cases (j - x) 0 with ⟨h, _⟩ | ⟨h, _⟩ <;> rcases max_cases (j - y) 0 with ⟨k, _⟩ | ⟨k, _⟩ <;>
              simp only [h, k] <;> linarith
      _ = y - x := by simp

theorem prize_antitone {jumps : ℝ} (positive : 0 ≤ jumps) : Antitone (prize law jumps) := fun x y order => by
  unfold prize
  rw [rent_eq, rent_eq]
  exact mul_le_mul_of_nonneg_left (sub_nonneg.1 (rent_close known order).1) positive

theorem prize_continuous (jumps : ℝ) : Continuous (prize law jumps) := by
  have rent : Continuous fun half => ∫ j, max (j - half) 0 ∂law := by
    refine (LipschitzWith.of_dist_le_mul (K := 1) fun x y => ?_).continuous
    rw [Real.dist_eq, Real.dist_eq, NNReal.coe_one, one_mul]
    rcases le_total x y with h | h
    · have := rent_close known h
      rw [abs_of_nonneg this.1, abs_sub_comm, abs_of_nonneg (sub_nonneg.2 h)]
      exact this.2
    · have := rent_close known h
      rw [abs_sub_comm, abs_of_nonneg this.1, abs_of_nonneg (sub_nonneg.2 h)]
      exact this.2
  have same : prize law jumps = fun half => jumps * ∫ j, max (j - half) 0 ∂law := funext fun half => by rw [prize, rent_eq]
  rw [same]
  exact rent.const_mul jumps

/-- There is at most one spread at which investors pay exactly what the races cost. -/
theorem spread_unique {jumps investors x y : ℝ} (often : 0 ≤ jumps) (some_investors : 0 < investors)
    (hx : investors * x = prize law jumps x) (hy : investors * y = prize law jumps y) : x = y := by
  have fall := prize_antitone known often
  rcases lt_trichotomy x y with h | h | h
  · have := fall h.le
    nlinarith
  · exact h
  · have := fall h.le
    nlinarith

/-- **Proposition 1: a spread without private information.** Everybody sees the news at the same moment, nobody bears a risk or a cost of holding a
position. Still, exactly one spread solves equation (3), and it is above zero as soon as some jumps are. Investors pay for the races. -/
theorem public_news_costs_a_spread {jumps investors : ℝ} (often : 0 < jumps) (some_investors : 0 < investors)
    (news : 0 < law (Ioi 0)) : ∃! half : ℝ, 0 < half ∧ investors * half = prize law jumps half := by
  have start : 0 < prize law jumps 0 := by
    unfold prize
    refine mul_pos often ?_
    rw [setIntegral_pos_iff_support_of_nonneg_ae]
    · refine news.trans_le (measure_mono fun j hj => ⟨?_, hj⟩)
      simpa using (ne_of_gt hj : j ≠ 0)
    · exact (ae_restrict_iff' measurableSet_Ioi).2 (Filter.Eventually.of_forall fun j hj => by simpa using (mem_Ioi.1 hj).le)
    · simpa using known.integrableOn
  set top := prize law jumps 0 / investors with htop
  have wide : 0 < top := div_pos start some_investors
  have cover : investors * top = prize law jumps 0 := by rw [htop]; field_simp
  have gap : Continuous fun half => investors * half - prize law jumps half := by
    have := prize_continuous known jumps
    fun_prop
  obtain ⟨half, ⟨low, _⟩, zero⟩ : (0 : ℝ) ∈ (fun half => investors * half - prize law jumps half) '' Icc 0 top := by
    refine intermediate_value_Icc wide.le gap.continuousOn ⟨by simp [start.le], ?_⟩
    have := prize_antitone known often.le wide.le
    linarith
  have solves : investors * half = prize law jumps half := by simpa [sub_eq_zero] using zero
  refine ⟨half, ⟨lt_of_le_of_ne low fun h => ?_, solves⟩, fun other h => spread_unique known often.le some_investors h.2 solves⟩
  rw [← h, mul_zero] at solves
  linarith

/-- **Propositions 3 and 5: the prize is a constant of the market design.** Compare two periods with the same jumps and the same investors but with a
different number of firms and a different price of being fast, for example because the technology got faster. Suppose that in both periods every firm
earns exactly what its speed costs, both as the firm with the resting orders and as a firm that tries to trade with them. Then the spread, the prize
and the total spent on speed are the same, and investors pay all of it. Real markets can break each of these assumptions: jumps get smaller or rarer
when the price moves less or the contracts follow each other more closely, investors come and go, and a firm that is faster than its rivals keeps a
profit. -/
theorem speed_does_not_shrink_the_prize {jumps investors : ℝ} (often : 0 ≤ jumps) (some_investors : 0 < investors)
    {half half' n n' speed speed' : ℝ} (firms : 0 < n) (firms' : 0 < n')
    (provider : providerProfit law jumps investors half n = speed) (sniper : sniperProfit law jumps half n = speed)
    (provider' : providerProfit law jumps investors half' n' = speed') (sniper' : sniperProfit law jumps half' n' = speed') :
    half = half' ∧ prize law jumps half = prize law jumps half' ∧ n * speed = n' * speed' ∧ n * speed = investors * half := by
  have balance {h m c : ℝ} (hm : 0 < m) (p : providerProfit law jumps investors h m = c) (s : sniperProfit law jumps h m = c) :
      investors * h = prize law jumps h ∧ m * c = investors * h := by
    have whole : prize law jumps h * ((m - 1) / m) + prize law jumps h * (1 / m) = prize law jumps h := by field_simp; ring
    have share : m * (prize law jumps h * (1 / m)) = prize law jumps h := by field_simp
    unfold providerProfit at p
    unfold sniperProfit at s
    have first : investors * h = prize law jumps h := by linarith
    exact ⟨first, by rw [← s, share, first]⟩
  obtain ⟨one, spent⟩ := balance firms provider sniper
  obtain ⟨two, spent'⟩ := balance firms' provider' sniper'
  have same := spread_unique known often some_investors one two
  subst same
  exact ⟨rfl, rfl, by rw [spent, spent'], spent⟩

end Prize

section Trade

/-- Profit of one dollar bought in the contract `a` and one dollar sold in the contract `b`, before costs. -/
noncomputable def pairProfit (a a' b b' : ℝ) : ℝ := (a' / a - 1) - (b' / b - 1)

/-- **What decides whether a gap pays.** The second contract usually costs `1 + usual` times the first one, and at the entry `gap` more than that.
When the distance is back at its usual value, the pair has earned the gap (as a share of the price of `b`, times the growth of the market), wherever
the market went. So the trade pays exactly when this exceeds what the order book takes for four orders plus four fees; it is not enough that the
distance returns. For a small gap that closes within seconds the two corrections hardly matter. That the distance returns is assumed, not shown. -/
theorem gap_pays_iff {a a' usual gap book fee : ℝ} (ha : 0 < a) (price : 0 < 1 + usual + gap) :
    0 < pairProfit a a' (a * (1 + usual + gap)) (a' * (1 + usual)) - book - 4 * fee
      ↔ book + 4 * fee < a' / a * (gap / (1 + usual + gap)) := by
  have earned : pairProfit a a' (a * (1 + usual + gap)) (a' * (1 + usual)) = a' / a * (gap / (1 + usual + gap)) := by
    unfold pairProfit
    field_simp
    ring
  rw [earned]
  constructor <;> intro h <;> linarith

end Trade

/-- The hypotheses of the first two theorems are possible: jumps of size one, one per second, and one investor per second give half a spread of 1/2.
Two firms that each pay 1/4 for speed and four firms that each pay 1/8 both earn exactly their costs at that spread. -/
example : (1 : ℝ) * (1 / 2) = prize (Measure.dirac 1) 1 (1 / 2) ∧
    providerProfit (Measure.dirac 1) 1 1 (1 / 2) 2 = 1 / 4 ∧ sniperProfit (Measure.dirac 1) 1 (1 / 2) 2 = 1 / 4 ∧
    providerProfit (Measure.dirac 1) 1 1 (1 / 2) 4 = 1 / 8 ∧ sniperProfit (Measure.dirac 1) 1 (1 / 2) 4 = 1 / 8 := by
  have whole : prize (Measure.dirac 1) 1 (1 / 2) = 1 / 2 := by
    rw [prize, rent_eq, integral_dirac]
    norm_num
  unfold providerProfit sniperProfit
  rw [whole]
  norm_num

end MechanicalArbitrage
