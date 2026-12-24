module

public import Common

/-!
# Jegadeesh (1990) after the sample: no day of closing pays for the trade

The bet on last month's losers against its winners can be closed on any day of the new month. Whatever day is chosen,
the profit is at most the sum of the good stretches less one round trip. The gains of the stretches and the cost of the round
trip were measured on similar sorts of all stocks, equally weighted; that one belongs to the other is an assumption.
-/

@[expose] public section

namespace ShortTermReversalOutcome

-- measured: days[Trading days = First][Later %]
/-- Gain of the first trading day of the month since 1988, in percent. -/
noncomputable def firstDay : ℝ := 0.9732
-- measured: days[Trading days = 2nd to 5th][Later %]
noncomputable def restOfWeek : ℝ := 0.557561
-- measured: days[Trading days = 6th to 10th][Later %]
noncomputable def secondWeek : ℝ := 0.0373749
-- measured: days[Trading days = 11th to last][Later %]
noncomputable def restOfMonth : ℝ := -0.255807
-- measured: costs[Years = Later][cost %]
/-- Cost of trading a similar sort for one month since 1988, with the spreads of Chen and Velikov, in percent. -/
noncomputable def cost : ℝ := 4.69729
-- measured: costs[Years = 2001–2017][cost %]
/-- The same since prices are quoted in cents. -/
noncomputable def costInCents : ℝ := 2.38603

/-- What the bet earns in each stretch of the month. -/
noncomputable def stretch : ℕ → ℝ
  | 0 => firstDay
  | 1 => restOfWeek
  | 2 => secondWeek
  | 3 => restOfMonth
  | _ => 0

/-- Closed after the first day, the first week, two weeks or the month: the gain never covers the round trip, not even
at the lower cost of the years since 2001. -/
theorem no_day_of_closing_pays {h : ℕ} (close : h ≤ 4) :
    ∑ j ∈ Finset.range h, stretch j - costInCents ≤ 0 ∧ ∑ j ∈ Finset.range h, stretch j - cost ≤ 0 := by
  constructor <;> refine Common.no_exit_pays stretch (n := 4) ?_ close <;>
    norm_num [Finset.sum_range_succ, stretch, firstDay, restOfWeek, secondWeek, restOfMonth, cost, costInCents]

end ShortTermReversalOutcome
