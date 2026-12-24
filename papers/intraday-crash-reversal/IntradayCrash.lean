module

public import Common

/-!
# Zawadowski, Andor and Kertész (2006): why a price that crashed may come back, and when that pays

The authors name two readings of the rebound. In both a fall is partly news, which stays, and partly pressure, which passes: sellers
who overreact or who must sell. From this they conclude that the rebound grows in proportion to the fall (section 2.2), and they measure the
proportion. The first theorem says what this number is. The second says why somebody is paid for buying: whoever takes over what
others must sell carries a risk, and the rebound is the reward that makes him take all of it. The third is the condition for a profit.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory

namespace IntradayCrash

section Slope

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} [IsProbabilityMeasure P]

/-- **What the slope measures.** A move is news plus pressure, the two are not correlated, and later only the pressure is taken back.
Then the slope of a regression of the later move on the first one is minus the share of pressure in the variance of the moves. -/
theorem slope_is_the_share_of_pressure {news pressure : Ω → ℝ} (hn : MemLp news 2 P) (hp : MemLp pressure 2 P)
    (unrelated : cov[news, pressure; P] = 0) :
    cov[news + pressure, -pressure; P] / Var[news + pressure; P]
      = -(Var[pressure; P] / (Var[news; P] + Var[pressure; P])) := by
  have top : cov[news + pressure, -pressure; P] = -Var[pressure; P] := by
    rw [covariance_neg_right, covariance_add_left hn hp hp, unrelated, zero_add, covariance_self hp.aemeasurable]
  have bottom : Var[news + pressure; P] = Var[news; P] + Var[pressure; P] := by
    rw [variance_add hn hp, unrelated]; ring
  rw [top, bottom, neg_div]

/-- So the slope lies between -1, all pressure, and 0, all news. -/
theorem slope_lies_between {news pressure : Ω → ℝ} (hn : MemLp news 2 P) (hp : MemLp pressure 2 P)
    (unrelated : cov[news, pressure; P] = 0) :
    -1 ≤ cov[news + pressure, -pressure; P] / Var[news + pressure; P] ∧ cov[news + pressure, -pressure; P] / Var[news + pressure; P] ≤ 0 := by
  rw [slope_is_the_share_of_pressure hn hp unrelated]
  have a := variance_nonneg news P
  have b := variance_nonneg pressure P
  exact ⟨neg_le_neg (div_le_one_of_le₀ (by linarith) (by linarith)), neg_nonpos.2 (div_nonneg b (by linarith))⟩

end Slope

section Reward

/-- What `amount` is worth to a buyer: the expected rebound less his cost, less a penalty for the risk that he carries. -/
noncomputable def worth (rebound cost aversion variance amount : ℝ) : ℝ := amount * (rebound - cost) - aversion * variance * amount ^ 2 / 2

/-- The amount that is best for him. -/
noncomputable def best (rebound cost aversion variance : ℝ) : ℝ := (rebound - cost) / (aversion * variance)

theorem best_is_best {rebound cost aversion variance : ℝ} (careful : 0 < aversion) (risky : 0 < variance) (amount : ℝ) :
    worth rebound cost aversion variance amount ≤ worth rebound cost aversion variance (best rebound cost aversion variance) := by
  have positive := mul_pos careful risky
  have key : rebound - cost = aversion * variance * best rebound cost aversion variance := by
    unfold best; field_simp
  have : worth rebound cost aversion variance (best rebound cost aversion variance) - worth rebound cost aversion variance amount
      = aversion * variance * (amount - best rebound cost aversion variance) ^ 2 / 2 := by
    unfold worth; linear_combination (best rebound cost aversion variance - amount) * key
  nlinarith [mul_nonneg positive.le (sq_nonneg (amount - best rebound cost aversion variance))]

/-- **Who is paid, and by whom.** `n` such buyers take exactly the amount `sold` by those who must sell when the price is expected
to come back by their cost plus a reward for risk. The reward grows with what must be sold and with the variance, both highest in a crash,
and shrinks with the number of buyers. -/
theorem the_rebound_pays_the_risk {rebound cost aversion variance sold : ℝ} {n : ℕ} (careful : 0 < aversion) (risky : 0 < variance)
    (somebody : 0 < n) : n * best rebound cost aversion variance = sold ↔ rebound = cost + aversion * variance * sold / n := by
  have count : (0 : ℝ) < n := by exact_mod_cast somebody
  unfold best
  constructor
  · intro h; rw [← h]; field_simp; ring
  · intro h; rw [h]; field_simp; ring

end Reward

/-- **The condition between gain and loss.** If the price is expected to take back the part `share` of a fall, buying it pays after costs
exactly for falls larger than the cost divided by that part. -/
theorem pays_iff_the_fall_is_large {share fall cost : ℝ} (some_pressure : 0 < share) : 0 < share * fall - cost ↔ cost / share < fall := by
  rw [div_lt_iff₀' some_pressure, sub_pos]

end IntradayCrash
