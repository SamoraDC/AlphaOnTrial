module

public import Common

/-!
# Avellaneda and Stoikov (2008) on a real market: why the profit became a loss

In the model an order that reaches the quote knows nothing about the next price move, so the dealer keeps the whole distance
between his quote and the market price. On a real market a quote is filled more often when the price is about to run through it. The first
theorem needs no more than that: whatever the rest of the market looks like, a dealer cannot keep more than the distance less
the fee. The second says which rebate would make good a given loss.
-/

@[expose] public section

open MeasureTheory

namespace MarketMakingOutcome

/-- `r` is the price move after the order, in favour of the dealer. If the price has no drift and a fill is not more likely
before a good move than before a bad one, a filled quote earns at most its distance from the market price, less the fee. -/
theorem keeps_at_most_the_distance (move : Measure ℝ) [IsProbabilityMeasure move] {fill : ℝ → ℝ} (falling : Antitone fill)
    (move_int : Integrable (fun r => r) move) (fill_int : Integrable fill move) (both_int : Integrable (fun r => r * fill r) move)
    (some_fills : 0 < ∫ r, fill r ∂move) (no_drift : ∫ r, r ∂move = 0) (distance fee : ℝ) :
    distance + (∫ r, r * fill r ∂move) / (∫ r, fill r ∂move) - fee ≤ distance - fee := by
  have := Common.filled_orders_earn_less move falling move_int fill_int both_int some_fills
  linarith

-- measured: by_year[Year = 2018][Half-spread (bp)]
/-- Average distance of the quotes in 2018, the widest of all years, in basis points of the price. -/
noncomputable def widest : ℝ := 5.13582
/-- What a regular customer of Binance pays per trade, 0.1%, in basis points. -/
noncomputable def regularFee : ℝ := 10

/-- With the fee of a regular customer no year of our data could pay, however harmless the orders had been. -/
theorem no_year_pays_the_regular_fee (move : Measure ℝ) [IsProbabilityMeasure move] {fill : ℝ → ℝ} (falling : Antitone fill)
    (move_int : Integrable (fun r => r) move) (fill_int : Integrable fill move) (both_int : Integrable (fun r => r * fill r) move)
    (some_fills : 0 < ∫ r, fill r ∂move) (no_drift : ∫ r, r ∂move = 0) {distance : ℝ} (year : distance ≤ widest) :
    distance + (∫ r, r * fill r ∂move) / (∫ r, fill r ∂move) - regularFee < 0 := by
  have := keeps_at_most_the_distance move falling move_int fill_int both_int some_fills no_drift distance regularFee
  have : widest < regularFee := by norm_num [widest, regularFee]
  linarith

/-- A dealer who keeps the part `kept` of the half-spread needs a rebate of at least `-kept` half-spreads per trade. -/
theorem rebate_needed {half kept rebate : ℝ} : 0 ≤ half * kept + rebate ↔ -kept * half ≤ rebate := by
  constructor <;> intro h <;> linarith

-- measured: after_the_trade[Trade valued = at the end of the session][Kept per trade %]
/-- What symmetric quotes kept of the half-spread, in percent: less than nothing. -/
noncomputable def keptPercent : ℝ := -354.083

/-- Before any fee the dealer would have needed a rebate of more than three and a half half-spreads per trade. -/
theorem lost_before_any_fee {half rebate : ℝ} (positive : 0 < half) (even : 0 ≤ half * (keptPercent / 100) + rebate) :
    3.5 * half < rebate := by
  have := rebate_needed.1 even
  have : (3.5 : ℝ) < -(keptPercent / 100) := by norm_num [keptPercent]
  nlinarith

end MarketMakingOutcome
