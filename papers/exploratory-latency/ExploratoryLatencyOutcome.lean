module

public import Common
public import Mathlib.Algebra.Order.Monovary

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2025) after the sample: how many of the lost races must be won

A backtest at the price last seen fills every order. A trader gets only some of them, and with those they lose money. How much faster must they be?
They keep the orders that they get today and win some of the races that they lose today. The first two theorems hold for any orders, gains and
chances: three averages of a backtest (gain on paper, share filled, gain of the filled orders) and the cost of a trade give the share of the lost
races that they need. The last two put our measured averages into them. That a missed order would have kept its whole gain, had it been filled, is an
assumption; it favours the strategy.
-/

@[expose] public section

open Finset

namespace ExploratoryLatencyOutcome

/-- The orders of a strategy. Nothing is assumed about which of them are missed. -/
structure Backtest (Order : Type*) [Fintype Order] where
  /-- how much each order counts, `1 / n` for a simple average of `n` orders -/
  weight : Order → ℝ
  /-- its gain at the price last seen, before costs, in basis points -/
  gain : Order → ℝ
  /-- the chance that the trader gets it at their speed of today; 0 or 1 for an order that was sent -/
  fill : Order → ℝ
  weight_nonneg : ∀ i, 0 ≤ weight i
  weight_sum : ∑ i, weight i = 1
  fill_le_one : ∀ i, fill i ≤ 1
  /-- some orders are missed -/
  missing : 0 < ∑ i, weight i * (1 - fill i)

namespace Backtest

variable {Order : Type*} [Fintype Order] (B : Backtest Order)

/-- The naive backtest: the average gain when every order is filled. -/
noncomputable def onPaper : ℝ := ∑ i, B.weight i * B.gain i

/-- Share of the orders that are filled today. -/
noncomputable def filled : ℝ := ∑ i, B.weight i * B.fill i

/-- Average gain of the orders that are filled today. -/
noncomputable def actual : ℝ := (∑ i, B.weight i * B.fill i * B.gain i) / B.filled

/-- Share of the orders that are missed today: the lost races. -/
noncomputable def missed : ℝ := ∑ i, B.weight i * (1 - B.fill i)

/-- Profit per order sent of a faster trader. They keep what is filled today and also get a missed order `i` with the chance `caught i`. Every filled
order pays `cost`: spread and fees. -/
noncomputable def profit (cost : ℝ) (caught : Order → ℝ) : ℝ :=
  ∑ i, B.weight i * (B.fill i + (1 - B.fill i) * caught i) * (B.gain i - cost)

/-- What the trader loses per order sent at their speed of today: they win none of the races that they lose today. -/
noncomputable def loss (cost : ℝ) : ℝ := -B.profit cost fun _ => 0

/-- Share of the lost races that the faster trader wins. -/
noncomputable def won (caught : Order → ℝ) : ℝ := (∑ i, B.weight i * (1 - B.fill i) * caught i) / B.missed

/-- The loss of today, as a part of the way from there to the profit on paper. -/
noncomputable def needed (cost : ℝ) : ℝ := B.loss cost / (B.loss cost + (B.onPaper - cost))

/-- The loss of today from two averages. -/
theorem loss_eq (some_filled : B.filled ≠ 0) (cost : ℝ) : B.loss cost = B.filled * (cost - B.actual) := by
  have : B.filled * B.actual = ∑ i, B.weight i * B.fill i * B.gain i := by rw [actual]; field_simp
  rw [mul_sub, this, loss, profit, filled, sum_mul, ← sum_sub_distrib, ← sum_neg_distrib]
  exact sum_congr rfl fun i _ => by ring

/-- Whoever wins the share `q` of the lost races, good and bad ones alike, stands at the share `q` of the way from the result of today to the profit
on paper. -/
theorem profit_mix (cost q : ℝ) : B.profit cost (fun _ => q) = q * (B.onPaper - cost) - (1 - q) * B.loss cost := by
  have paper : B.onPaper - cost = ∑ i, B.weight i * (B.gain i - cost) := by
    simp only [mul_sub, sum_sub_distrib, ← sum_mul, B.weight_sum, onPaper, one_mul]
  rw [paper, loss, profit, profit, mul_sum, mul_neg, sub_neg_eq_add, mul_sum, ← sum_add_distrib]
  exact sum_congr rfl fun i _ => by ring

theorem won_const (q : ℝ) : B.won (fun _ => q) = q := by
  have : B.missed ≠ 0 := B.missing.ne'
  rw [won, ← sum_mul]
  exact mul_div_cancel_left₀ q this

/-- **How many of the lost races must be won.** Today the trader loses money. Being faster can make it pay exactly when the naive backtest exceeds the
cost of a trade: it is the ceiling for the fastest trader and no forecast for anybody else. Then they earn money exactly when they win more than the
share `needed` of the races that they lose today, a share between 0 and 1. Here they win good and bad races equally often. -/
theorem pays_iff_enough_races_won {cost : ℝ} (loses : 0 < B.loss cost) :
    ((∃ q, 0 ≤ q ∧ q ≤ 1 ∧ 0 < B.profit cost fun _ => q) ↔ cost < B.onPaper)
      ∧ (cost < B.onPaper → 0 < B.needed cost ∧ B.needed cost < 1 ∧ ∀ q, 0 < B.profit cost (fun _ => q) ↔ B.needed cost < q) := by
  have enough : cost < B.onPaper → 0 < B.needed cost ∧ B.needed cost < 1 ∧
      ∀ q, 0 < B.profit cost (fun _ => q) ↔ B.needed cost < q := fun covers => by
    have total : 0 < B.loss cost + (B.onPaper - cost) := by linarith
    refine ⟨div_pos loses total, (div_lt_one total).2 (by linarith), fun q => ?_⟩
    rw [profit_mix, needed, div_lt_iff₀ total]
    constructor <;> intro h <;> linarith
  refine ⟨⟨?_, fun covers => ⟨1, by norm_num, le_rfl, ((enough covers).2.2 1).2 (enough covers).2.1⟩⟩, enough⟩
  rintro ⟨q, low, high, pays⟩
  rw [profit_mix] at pays
  by_contra dear
  have a := mul_nonneg (sub_nonneg.2 high) loses.le
  have b := mul_nonneg low (sub_nonneg.2 (not_lt.1 dear))
  linarith

/-- **If the best races are the hardest to win, the needed share is no smaller.** Crowding says that a missed order with a larger gain is never easier
to get. Then a profit still needs a backtest above the cost, and more than the share `needed` of the lost races. Only somebody with a signal of their
own, who wins the best races more often than the others, could manage with less. -/
theorem hard_races_need_no_less {cost : ℝ} (loses : 0 < B.loss cost) {caught : Order → ℝ} (low : ∀ i, 0 ≤ caught i) (high : ∀ i, caught i ≤ 1)
    (harder : Antivary caught B.gain) (pays : 0 < B.profit cost caught) :
    cost < B.onPaper ∧ B.needed cost < B.won caught := by
  have hv : ∀ i, 0 ≤ B.weight i * (1 - B.fill i) := fun i => mul_nonneg (B.weight_nonneg i) (sub_nonneg.2 (B.fill_le_one i))
  have positive : 0 < B.missed := B.missing
  set v : Order → ℝ := fun i => B.weight i * (1 - B.fill i) with hvdef
  have pairs : 0 ≤ ∑ i, ∑ j, v i * v j * ((caught i - caught j) * (B.gain j - B.gain i)) := by
    refine sum_nonneg fun i _ => sum_nonneg fun j _ => mul_nonneg (mul_nonneg (hv i) (hv j)) ?_
    rcases lt_trichotomy (B.gain i) (B.gain j) with h | h | h
    · exact mul_nonneg (sub_nonneg.2 (harder h)) (sub_nonneg.2 h.le)
    · simp [h]
    · exact mul_nonneg_of_nonpos_of_nonpos (sub_nonpos.2 (harder h)) (sub_nonpos.2 h.le)
  have expand : ∑ i, ∑ j, v i * v j * ((caught i - caught j) * (B.gain j - B.gain i))
      = 2 * ((∑ i, v i * caught i) * (∑ i, v i * (B.gain i - cost)) - (∑ i, v i) * ∑ i, v i * caught i * (B.gain i - cost)) := by
    have split : ∀ i j, v i * v j * ((caught i - caught j) * (B.gain j - B.gain i))
        = (v i * caught i) * (v j * (B.gain j - cost)) - v i * (v j * caught j * (B.gain j - cost))
          - (v i * caught i * (B.gain i - cost)) * v j + (v i * (B.gain i - cost)) * (v j * caught j) := fun i j => by ring
    simp only [split, sum_add_distrib, sum_sub_distrib, ← mul_sum, ← sum_mul]
    ring
  have at_most : B.profit cost caught ≤ B.profit cost fun _ => B.won caught := by
    have cut : ∀ c : Order → ℝ, B.profit cost c = -B.loss cost + ∑ i, v i * c i * (B.gain i - cost) := fun c => by
      rw [loss, neg_neg, profit, profit, ← sum_add_distrib]
      exact sum_congr rfl fun i _ => by simp only [hvdef]; ring
    rw [cut, cut]
    have same : ∑ i, v i * B.won caught * (B.gain i - cost) = (∑ i, v i * caught i) * (∑ i, v i * (B.gain i - cost)) / B.missed := by
      rw [won, mul_div_right_comm, mul_sum]
      exact sum_congr rfl fun i _ => by ring
    have : B.missed = ∑ i, v i := rfl
    rw [same, add_le_add_iff_left, le_div_iff₀ positive, this]
    rw [expand] at pairs
    linarith
  have share : 0 ≤ B.won caught ∧ B.won caught ≤ 1 := by
    refine ⟨div_nonneg (sum_nonneg fun i _ => mul_nonneg (hv i) (low i)) positive.le, (div_le_one positive).2 ?_⟩
    exact sum_le_sum fun i _ => mul_le_of_le_one_right (hv i) (high i)
  have would := pays.trans_le at_most
  have covers := (B.pays_iff_enough_races_won loses).1.1 ⟨_, share.1, share.2, would⟩
  exact ⟨covers, (((B.pays_iff_enough_races_won loses).2 covers).2.2 _).1 would⟩

end Backtest

-- measured: years[Half-year = the paper's week][On paper, bp]
/-- Average gain of a lead-lag order at the price last seen, in basis points, in the week of the paper. -/
noncomputable def paperThen : ℝ := 1.42948
-- measured: years[Half-year = the paper's week][Filled %]
/-- Orders that find this price or a better one in the next book, in percent. -/
noncomputable def filledThen : ℝ := 41.3413
-- measured: years[Half-year = the paper's week][Filled orders, bp]
noncomputable def gainThen : ℝ := 0.61206
-- measured: years[Half-year = 2026, second half][On paper, bp]
/-- The same three numbers in the last half-year of the data. -/
noncomputable def paperNow : ℝ := 3.22351
-- measured: years[Half-year = 2026, second half][Filled %]
noncomputable def filledNow : ℝ := 4.21774
-- measured: years[Half-year = 2026, second half][Filled orders, bp]
noncomputable def gainNow : ℝ := 0.522507

/-- The backtest more than doubled. What reached a trader per order sent, the filled share times the gain of a filled order, fell to less than a tenth
of its first value. -/
theorem the_backtest_grew_and_the_money_did_not :
    2 * paperThen < paperNow ∧ 10 * (filledNow / 100 * gainNow) < filledThen / 100 * gainThen := by
  constructor <;> norm_num [paperThen, paperNow, filledThen, filledNow, gainThen, gainNow]

/-- The lowest public fee for a market order on this contract, 0.018% from August 2024 to at least 17 October 2026, according to `catalogue/fees.csv`;
this is not a measurement. Before, it was 2.5 basis points or more, and a regular client pays 5.5 or more in all these years. The rule buys and sells
in turn, so each order closes one position and opens the next. So we count one fee per order, like the paper (p. 943). -/
noncomputable def lowestFee : ℝ := 1.8
/-- Whoever does not wait for the next order of the rule and closes after these seconds pays two fees for each order. -/
noncomputable def twoFees : ℝ := 2 * lowestFee
/-- The same from 7 December 2026: 0.015% each. -/
noncomputable def twoFeesNow : ℝ := 2 * 1.5

/-- **The fee decides whether speed can help.** The half-year with the largest gain on paper was the last one. Take any orders with its three
averages. If an order costs twice the lowest fee or more, and so for every regular client, nobody earns money, not even whoever wins every race, as
long as the best races are not the easier ones. At any cost between the gain of the filled orders and the gain on paper a share of the lost races is
enough: about 4% at the lowest fee paid once, about 32% at the fee of December paid twice, both before any spread. (Some filled orders got a better
price than on paper. This is included in our average of the filled orders but not in the backtest, so the true share is, if anything, lower.) -/
theorem races_needed_at_the_public_fee {Order : Type*} [Fintype Order] (B : Backtest Order) (paper : B.onPaper = paperNow)
    (share : B.filled = filledNow / 100) (got : B.actual = gainNow) :
    (∀ cost, twoFees ≤ cost → ∀ caught : Order → ℝ, (∀ i, 0 ≤ caught i) → (∀ i, caught i ≤ 1) → Antivary caught B.gain →
        B.profit cost caught ≤ 0)
      ∧ (∀ cost, gainNow < cost → cost < paperNow → ∀ q, 0 < B.profit cost (fun _ => q) ↔ B.needed cost < q)
      ∧ (0.036 < B.needed lowestFee ∧ B.needed lowestFee < 0.037)
      ∧ (0.31 < B.needed twoFeesNow ∧ B.needed twoFeesNow < 0.32) := by
  have some_filled : B.filled ≠ 0 := by rw [share]; norm_num [filledNow]
  have today : ∀ cost, B.loss cost = filledNow / 100 * (cost - gainNow) := fun cost => by rw [B.loss_eq some_filled, share, got]
  have loses : ∀ cost, gainNow < cost → 0 < B.loss cost := fun cost dearer => by
    rw [today]
    exact mul_pos (by norm_num [filledNow]) (sub_pos.2 dearer)
  refine ⟨fun cost dear caught low high harder => ?_, fun cost dearer covers => ?_, ?_, ?_⟩
  · have above : paperNow < cost := lt_of_lt_of_le (by norm_num [paperNow, twoFees, lowestFee]) dear
    have dearer : gainNow < cost := lt_trans (by norm_num [paperNow, gainNow]) above
    by_contra pays
    have := (B.hard_races_need_no_less (loses cost dearer) low high harder (not_le.1 pays)).1
    rw [paper] at this
    exact lt_asymm this above
  · exact ((B.pays_iff_enough_races_won (loses cost dearer)).2 (by rwa [paper])).2.2
  · rw [Backtest.needed, today, paper]
    constructor <;> norm_num [filledNow, gainNow, lowestFee, paperNow]
  · rw [Backtest.needed, today, paper]
    constructor <;> norm_num [filledNow, gainNow, twoFeesNow, paperNow]

/-- Such orders exist: one kind that is filled and one kind that is missed, with our three averages. -/
example : ∃ B : Backtest (Fin 2), B.onPaper = paperNow ∧ B.filled = filledNow / 100 ∧ B.actual = gainNow := by
  refine ⟨{ weight := ![filledNow / 100, 1 - filledNow / 100]
            gain := ![gainNow, (paperNow - filledNow / 100 * gainNow) / (1 - filledNow / 100)]
            fill := ![1, 0]
            weight_nonneg := ?_, weight_sum := ?_, fill_le_one := ?_, missing := ?_ }, ?_, ?_, ?_⟩
  · intro i; fin_cases i <;> norm_num [filledNow]
  · simp
  · intro i; fin_cases i <;> simp
  · norm_num [filledNow]
  · norm_num [Backtest.onPaper, filledNow, gainNow, paperNow]
  · norm_num [Backtest.filled]
  · norm_num [Backtest.actual, Backtest.filled, filledNow, gainNow]

end ExploratoryLatencyOutcome
