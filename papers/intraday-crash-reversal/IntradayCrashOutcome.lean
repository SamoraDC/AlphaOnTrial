module

public import Common

/-!
# Zawadowski, Andor and Kertész (2006) after the sample: how much of a crash has to come back

A buyer of crashes pays the same costs for a small and for a large fall. What decides is the part of the fall that comes back. The
article found a quarter of it on Nasdaq. This file says how little would have been enough, and that no choice of larger crashes can help when
nothing comes back.

That the expected rise is the same part of every fall is an assumption of `no_filter_helps`, not something that the data show. The measured
numbers are averages with an error: before costs the late buyer's loss may be chance.
-/

@[expose] public section

namespace IntradayCrashOutcome

/-- What a buyer keeps on average, in percent: the part `share` of the average fall that comes back, less the costs of both trades. -/
def kept (share fall cost : ℝ) : ℝ := share * fall - cost

/-- **The part that is needed.** Buying pays exactly when more than the cost divided by the average fall comes back. -/
theorem pays_iff_enough_comes_back {share fall cost : ℝ} (falls : 0 < fall) : 0 < kept share fall cost ↔ cost / fall < share := by
  rw [div_lt_iff₀ falls, kept]
  constructor <;> intro <;> linarith

/-- **No filter helps when nothing comes back.** If the expected rise is a fixed part of the fall and that part is not above zero, every rule that
picks crashes by their size loses, however large the falls it waits for; and then larger falls lose at least as much as small ones. -/
theorem no_filter_helps {share cost small large : ℝ} (nothing : share ≤ 0) (costly : 0 < cost) (falls : 0 ≤ small) (larger : small ≤ large) :
    kept share large cost ≤ kept share small cost ∧ kept share small cost < 0 := by
  unfold kept
  constructor
  · nlinarith
  · nlinarith [mul_nonneg (neg_nonneg.2 nothing) falls]

/-- Average fall of the crashes from 2021 to November 2026, in percent. It is an average over crashes, the two numbers below are averages over
days, so the part that was needed is approximate. -/
-- measured: together[Events that count = an hour apart, as in the paper][Fall %]
noncomputable def fall : ℝ := 8.01862
/-- What the price gave back to a buyer who came within five minutes, an hour later. -/
-- measured: late_buyer.after_sample.estimate
noncomputable def cameBack : ℝ := -0.0695443
/-- What he kept after the costs of both trades; the difference to `cameBack` is the cost. -/
-- measured: late_buyer.after_sample.net.estimate
noncomputable def left : ℝ := -0.379131

/-- About a twenty-fifth of the fall would have been enough to pay for the two trades. The measured
average was slightly less than nothing. -/
theorem a_twenty_fifth_was_needed : 0.038 < (cameBack - left) / fall ∧ (cameBack - left) / fall < 0.039 ∧ cameBack / fall < 0 := by
  refine ⟨?_, ?_, ?_⟩ <;> norm_num [cameBack, left, fall]

/-- So the late buyer stood, with these averages, on the losing side of the condition. -/
theorem the_late_buyer_lost : ¬ 0 < kept (cameBack / fall) fall (cameBack - left) := by
  rw [pays_iff_enough_comes_back (by norm_num [fall])]
  norm_num [cameBack, left, fall]

end IntradayCrashOutcome
