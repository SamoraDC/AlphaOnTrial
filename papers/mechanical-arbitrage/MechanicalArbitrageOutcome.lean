module

public import Common

/-!
# Budish, Cramton and Shim (2015) on Bitcoin, 2023 to 2026: the prize is the same for all, the cost is not

A gap between two contracts on the same asset is open to everybody. What it leaves after the book, `left`, depends on how late a trader comes.
What he pays depends on his fee, and he pays it four times: both contracts, in and out. All numbers are in basis points of one leg.

The first theorem holds for any such gap. It says who can gain from speed at all. The others put our averages into it.
-/

@[expose] public section

namespace MechanicalArbitrageOutcome

/-- What a round trip leaves after four fees to a trader who comes `delay` seconds late. `left` is what is left of the gap after the book. -/
def profit (left : ℝ → ℝ) (fee delay : ℝ) : ℝ := left delay - 4 * fee

/-- **Speed helps only below a certain fee.** If waiting never makes a gap better, there is a delay at which the trade pays exactly when the fee is
below a quarter of what the gap leaves without any delay. For everybody else a faster line only makes the loss smaller. -/
theorem speed_helps_only_below_a_fee {left : ℝ → ℝ} (later_is_never_better : AntitoneOn left (Set.Ici 0)) {fee : ℝ} :
    (∃ delay, 0 ≤ delay ∧ 0 < profit left fee delay) ↔ fee < left 0 / 4 := by
  constructor
  · rintro ⟨delay, late, pays⟩
    have := later_is_never_better (Set.mem_Ici.2 le_rfl) (Set.mem_Ici.2 late) late
    unfold profit at pays
    linarith
  · intro cheap
    exact ⟨0, le_rfl, by unfold profit; linarith⟩

-- measured: both_legs[Delay, s = 0][Before fees]
/-- What an order of 10,000 dollars in each leg keeps after the book and before fees, by delay. -/
noncomputable def now : ℝ := 0.197185
-- measured: both_legs[Delay, s = 0.1][Before fees]
noncomputable def tenth : ℝ := -0.0247741
-- measured: both_legs[Delay, s = 0.2][Before fees]
noncomputable def fifth : ℝ := -0.0952935
-- measured: both_legs[Delay, s = 0.5][Before fees]
noncomputable def half : ℝ := -0.20245
-- measured: both_legs[Delay, s = 1][Before fees]
noncomputable def second : ℝ := -0.28242

/-- The assumption of the first theorem at the five delays that we measured: on average, each wait costs something. -/
theorem waiting_cost_something_each_time : tenth < now ∧ fifth < tenth ∧ half < fifth ∧ second < half := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> norm_num [now, tenth, fifth, half, second]

-- measured: both_legs[Delay, s = 0][At mid-prices]
/-- The same round trip without delay at mid-prices. -/
noncomputable def atMid : ℝ := 1.13543
-- measured: both_legs[Delay, s = 0][Half-spreads]
/-- The least that four orders at the market pay to the book, whatever their size. -/
noncomputable def halfSpreads : ℝ := 0.109571
-- measured: both_legs[Delay, s = 0][After the best fees]
noncomputable def afterBestFees : ℝ := -8.09897
/-- The best public fee for one order, averaged over the days: a quarter of what the four fees took. -/
noncomputable def bestFee : ℝ := (now - afterBestFees) / 4

/-- **What went wrong.** No order at the market, however small and however fast, earns the average best public fee, nor any higher one. The start is the most
that an order can keep: it pays only the half-spreads and has no delay. -/
theorem no_speed_pays_a_public_fee {left : ℝ → ℝ} (later_is_never_better : AntitoneOn left (Set.Ici 0)) (start : left 0 ≤ atMid - halfSpreads)
    {fee : ℝ} (public_fee : bestFee ≤ fee) {delay : ℝ} (late : 0 ≤ delay) : profit left fee delay ≤ 0 := by
  by_contra pays
  have cheap := (speed_helps_only_below_a_fee later_is_never_better).1 ⟨delay, late, not_le.1 pays⟩
  have dear : (atMid - halfSpreads) / 4 < bestFee := by norm_num [atMid, halfSpreads, bestFee, now, afterBestFees]
  linarith

/-- Whoever does earn something with four orders at the market, at any speed, pays less than an eighth of the best public fee, averaged over the days. -/
theorem who_earns_pays_less_than_an_eighth {left : ℝ → ℝ} (later_is_never_better : AntitoneOn left (Set.Ici 0))
    (start : left 0 ≤ atMid - halfSpreads) {fee delay : ℝ} (late : 0 ≤ delay) (earns : 0 < profit left fee delay) : 8 * fee < bestFee := by
  have cheap := (speed_helps_only_below_a_fee later_is_never_better).1 ⟨delay, late, earns⟩
  have dear : 2 * (atMid - halfSpreads) < bestFee := by norm_num [atMid, halfSpreads, bestFee, now, afterBestFees]
  linarith

/-- The hypotheses are possible together: a gap that starts at the measured size and loses one basis point per second. -/
example : AntitoneOn (fun delay : ℝ => atMid - halfSpreads - delay) (Set.Ici 0) := fun _ _ _ _ h => by
  dsimp only
  linarith

end MechanicalArbitrageOutcome
