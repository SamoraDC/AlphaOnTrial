module

public import Common

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2025) after the sample: the gain is there, the order comes too late

A strategy sends two sorts of orders. Those that many want are the good ones: the price runs away and only the share `q` of them is
filled. The others are always filled, because nobody races for them. `winners` and `others` are the numbers of both sorts, `gain` and `rest`
what a filled order of each earns before costs, in basis points.

The first three theorems hold for any such strategy. They say that the average filled order gets better with `q`, how large `q` must be to
pay a cost, and that a higher cost needs a larger `q`. The last two put our measured averages into them. There the good orders are those that missed the price last seen, and the others
those that found it still in the next book. That a missed order would have kept its whole gain if it had been filled is an assumption;
it favours the strategy.
-/

@[expose] public section

namespace ExploratoryLatencyOutcome

/-- Average gain of the filled orders, before costs, when the share `q` of the good ones is filled. -/
noncomputable def average (winners others gain rest q : ℝ) : ℝ := (q * winners * gain + others * rest) / (q * winners + others)

/-- What all filled orders leave together when each of them costs `cost`: spread and fees. -/
def profit (winners others gain rest cost q : ℝ) : ℝ := q * winners * (gain - cost) + others * (rest - cost)

/-- **The slower, the worse.** Whoever gets fewer of the good orders keeps a worse average, although each order is as good as before. -/
theorem average_rises_with_the_good_fills {winners others gain rest q r : ℝ} (some_good : 0 < winners) (some_others : 0 < others)
    (better : rest < gain) (share : 0 ≤ q) (faster : q < r) :
    average winners others gain rest q < average winners others gain rest r := by
  have hq : 0 < q * winners + others := by positivity
  have hr : 0 < r * winners + others := by
    have : 0 < r := share.trans_lt faster
    positivity
  rw [average, average, div_lt_div_iff₀ hq hr]
  have key : 0 < (r - q) * winners * others * (gain - rest) :=
    mul_pos (mul_pos (mul_pos (sub_pos.2 faster) some_good) some_others) (sub_pos.2 better)
  nlinarith

/-- **When it pays.** If a good order is worth more than it costs, the strategy earns money exactly when it gets more than a certain share of
the good orders. If even a good order is not worth its cost, no share is
enough, not even all of them: then speed does not help. -/
theorem pays_iff_enough_good_fills {winners others gain rest cost : ℝ} (some_good : 0 < winners) (some_others : 0 < others)
    (better : rest < gain) :
    (cost < gain → ∀ q, 0 < profit winners others gain rest cost q ↔ others * (cost - rest) / (winners * (gain - cost)) < q) ∧
      (gain ≤ cost → ∀ q, 0 ≤ q → profit winners others gain rest cost q < 0) := by
  constructor
  · intro worth q
    rw [div_lt_iff₀ (mul_pos some_good (sub_pos.2 worth)), profit]
    constructor <;> intro h <;> nlinarith
  · intro dear q share
    have a : q * winners * (gain - cost) ≤ 0 := mul_nonpos_of_nonneg_of_nonpos (by positivity) (by linarith)
    have b : others * (rest - cost) < 0 := mul_neg_of_pos_of_neg some_others (by linarith)
    unfold profit
    linarith

/-- **Costs raise the bar.** As long as a good order is worth its cost, a dearer trade needs a larger share of the good orders. -/
theorem threshold_rises_with_the_cost {winners others gain rest cost dearer : ℝ} (some_good : 0 < winners) (some_others : 0 < others)
    (better : rest < gain) (more : cost < dearer) (worth : dearer < gain) :
    others * (cost - rest) / (winners * (gain - cost)) < others * (dearer - rest) / (winners * (gain - dearer)) := by
  rw [div_lt_div_iff₀ (mul_pos some_good (by linarith)) (mul_pos some_good (sub_pos.2 worth))]
  have key : 0 < others * winners * ((dearer - cost) * (gain - rest)) :=
    mul_pos (mul_pos some_others some_good) (mul_pos (sub_pos.2 more) (sub_pos.2 better))
  linarith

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

/-- The backtest more than doubled. What reached a trader per order sent, the filled share times the gain of a filled order, fell to less than a
tenth. -/
theorem the_backtest_grew_and_the_money_did_not :
    2 * paperThen < paperNow ∧ 10 * (filledNow / 100 * gainNow) < filledThen / 100 * gainThen := by
  constructor <;> norm_num [paperThen, paperNow, filledThen, filledNow, gainThen, gainNow]

/-- What the missed orders of the last half-year earned on paper: the rest of the backtest once the filled ones are taken out. Some
filled orders got a slightly better price than on paper, so this is a little too low. -/
noncomputable def missedNow : ℝ := (paperNow - filledNow / 100 * gainNow) / (1 - filledNow / 100)

-- measured: delay_inverse[Delay, s = 0.1][Before fees]
/-- Round trip on the same contract with the shared yardstick. Only the difference to the next number is used: two of the lowest public fees. -/
noncomputable def beforeFees : ℝ := -0.41569
-- measured: delay_inverse[Delay, s = 0.1][After the best fees]
noncomputable def afterBestFees : ℝ := -4.75786

/-- Even the missed orders of the best half-year earned less than two market orders cost at the lowest public fee, averaged over the years. So
at this cost no share of them would have been enough for whoever closes the position after these seconds. -/
theorem no_speed_would_have_paid :
    ∀ q, 0 ≤ q → profit (1 - filledNow / 100) (filledNow / 100) missedNow gainNow (beforeFees - afterBestFees) q < 0 :=
  (pays_iff_enough_good_fills (by norm_num [filledNow]) (by norm_num [filledNow])
    (by norm_num [missedNow, paperNow, filledNow, gainNow])).2
    (by norm_num [missedNow, paperNow, filledNow, gainNow, beforeFees, afterBestFees])

end ExploratoryLatencyOutcome
