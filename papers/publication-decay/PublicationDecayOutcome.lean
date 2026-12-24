module

public import Common

/-!
# McLean and Pontiff (2016) after their sample: why the fall stops above zero

Traders who read about a signal compete for it, but none of them trades below his own cost. In such a market the return falls
towards the cost of those who trade and not towards zero. So what is left says something about them: it is at least their cost.
-/

@[expose] public section

open Common

namespace PublicationDecayOutcome

/-- With any number of equal competitors the return that is left is at least their cost. -/
theorem what_is_left_covers_the_cost {gap cost impact : ℝ} (n : ℕ) (pays : cost ≤ gap) (positive : 0 < impact) :
    cost ≤ gapLeft gap cost impact n := by
  rw [gap_left gap cost impact n positive]
  have : 0 ≤ (gap - cost) / (n + 1) := div_nonneg (sub_nonneg.2 pays) (by positivity)
  linarith

-- measured: sides[Months = After publication][Long minus short %]
/-- Average return of the published signals after publication, percent per month. -/
noncomputable def left : ℝ := 0.307982
-- measured: sides[Months = After publication][Short side %]
/-- The part of it that comes from the stocks sold short. -/
noncomputable def leftOnTheShortSide : ℝ := 0.207618

/-- If the later average is the rest of such a competition, trading one of these signals costs the competitors at most 0.31% a month. -/
theorem their_cost_is_at_most {gap cost impact : ℝ} {n : ℕ} (pays : cost ≤ gap) (positive : 0 < impact)
    (rest : gapLeft gap cost impact n = left) : cost ≤ 0.307982 := by
  have := what_is_left_covers_the_cost n pays positive
  rw [rest] at this
  simpa [left] using this

/-- Two thirds of the rest lie on the side where the trader must also borrow the stock. -/
theorem most_is_left_where_trading_is_hard : 0.67 * left < leftOnTheShortSide := by norm_num [left, leftOnTheShortSide]

end PublicationDecayOutcome
