module

public import Common

/-!
# Fil and Kristoufek (2020): what a pair that comes together really earns

The rule takes from the price changes of each coin their average in the formation period, divides them by their standard deviation in that
period, adds them up and compares the two sums. It opens a pair when the sums have drifted apart and closes it when they meet again, with one
dollar on each side. It is said to be neutral: whatever the market does, the gap closes and pays. The theorems say how far this is true.
Returns are logarithmic and small, as in the rule itself.
-/

@[expose] public section

namespace CryptoPairs

/-- Profit of a dollar long in the coin that fell behind and a dollar short in the other, when these are their returns. -/
def profit (behind ahead : ℝ) : ℝ := behind - ahead

/-- The two sums meet again: `ahead` and `behind` are the returns while the pair is open, `m` and `k` what the coins would have gained in
that time at their average pace of the formation period, `a` and `b` the standard deviations of their price changes, and `s` is the gap at
the opening, in these units. -/
def Meet (a b m k s ahead behind : ℝ) : Prop := (ahead - m) / a - (behind - k) / b = -s

/-- **A pair that has come together.** The profit is the gap, turned into returns, less the lead that the old trends gave to the dear
coin, plus a bet on the direction of the market that vanishes only if both coins are equally restless. -/
theorem profit_when_they_meet {a b m k s ahead behind : ℝ} (ha : 0 < a) (hb : 0 < b) (meet : Meet a b m k s ahead behind) :
    profit behind ahead = a * s - (m - k) + (1 - a / b) * (behind - k) := by
  have : ahead = m + a * ((behind - k) / b - s) := by
    unfold Meet at meet
    field_simp at meet ⊢
    linarith
  rw [profit, this]
  field_simp
  ring

/-- The gain is sure, whatever the market does, exactly when the two coins are equally restless and the gap is wider than the difference
of the old trends. Otherwise a pair can come together and lose money. -/
theorem sure_iff_equally_restless {a b m k s : ℝ} (ha : 0 < a) (hb : 0 < b) :
    (∀ ahead behind : ℝ, Meet a b m k s ahead behind → 0 < profit behind ahead) ↔ a = b ∧ m - k < a * s := by
  constructor
  · intro sure
    have equal : a = b := by
      by_contra unequal
      have slope : 1 - a / b ≠ 0 := by
        intro h
        apply unequal
        field_simp at h
        linarith
      -- a market move that eats the gap
      let move := -(a * s - (m - k)) / (1 - a / b)
      have meet : Meet a b m k s (m + a * (move / b - s)) (k + move) := by
        unfold Meet
        field_simp
        ring
      have gain := sure _ _ meet
      rw [profit_when_they_meet ha hb meet, add_sub_cancel_left, mul_div_cancel₀ _ slope] at gain
      linarith
    subst equal
    have meet : Meet a a m k s (m - a * s) k := by
      unfold Meet
      field_simp
      ring
    have gain := sure _ _ meet
    rw [profit] at gain
    exact ⟨rfl, by linarith⟩
  · rintro ⟨rfl, wide⟩ ahead behind meet
    rw [profit_when_they_meet ha ha meet, div_self ha.ne']
    linarith

/-- **The condition between gain and loss** for two equally restless coins: the gap at the opening must be wider than the cost of the trade
and the difference of the old trends, divided by the standard deviation. In calm markets the same gap in standard deviations is worth
less, and the cost stays. -/
theorem pays_iff_the_gap_is_wide {a m k s ahead behind cost : ℝ} (ha : 0 < a) (meet : Meet a a m k s ahead behind) :
    0 < profit behind ahead - cost ↔ (cost + (m - k)) / a < s := by
  rw [profit_when_they_meet ha ha meet, div_self ha.ne', div_lt_iff₀ ha]
  constructor <;> intro h <;> linarith

/-- The hypotheses can hold together: a gap of three units closes because the dear coin falls by three. -/
example : Meet 1 1 0 0 3 (-3) 0 ∧ profit 0 (-3) = 3 := by
  unfold Meet profit
  norm_num

end CryptoPairs
