module

public import Common
public import ShortTermReversal

/-!
# Jegadeesh (1990) after the sample: the spread decided, and closing early does not get around it

* `pays_iff`: in the model of the first file, the trade pays exactly when the part of the spread that a trader pays costs less than
  the measured profit without its bounce between bid and ask.
* `the_spread_decided`: with the profit and the cost that we measured, whoever pays 74% of the spreads or more in the sample, or 65% or more
  in 2001–2017, does not gain on average. Profit and cost belong to the same sort: the tenths of all stocks, equally weighted, of Chen and
  Zimmermann. The costs end in 2017.
* `closing_early_needs_a_hidden_peak`: the gain comes early in the month, so why not close early? At no moment that we measured does it
  cover a round trip. The days between these moments are not measured, so the theorem says what would have to happen there.
  Here the daily gains belong to one sort and the cost to a similar one; that they go together is an assumption. The gains are
  intercepts, beyond what the average stock explains, and returns within a stretch are compounded, so that days add up only roughly:
  the four stretches make 1.31%, the whole month 1.27%.
-/

@[expose] public section

open MeasureTheory Finset ShortTermReversal

namespace ShortTermReversalOutcome

/-! ### Who can afford the trade -/

variable {Ω Stock : Type*} [MeasurableSpace Ω] [Fintype Stock] {P : Measure Ω} [IsProbabilityMeasure P]

/-- **What decides.** Somebody who pays the part `paid` of every spread gains on average exactly when this costs less than the profit
at recorded prices without the bounce. -/
theorem pays_iff [Nonempty Stock] (M : Market P Stock) (paid : ℝ) :
    0 < ∫ ω, M.tradedProfit paid M.oldReturn ω ∂P
      ↔ paid * M.fullCost < ∫ ω, M.recordedProfit M.oldReturn ω ∂P - M.bounce := by
  rw [traded_profit, recorded_profit]
  constructor <;> intro h <;> linarith

/-- A market in which the average profit at recorded prices and the cost at full spreads are, for bets of some size `scale`, the two
given numbers. -/
def Shows (M : Market P Stock) (earned cost : ℝ) : Prop :=
  ∃ scale > 0, ∫ ω, M.recordedProfit M.oldReturn ω ∂P = scale * earned ∧ M.fullCost = scale * cost

/-- If a part of the full cost is at least the measured profit, whoever pays it loses, or at best gains nothing. -/
theorem loses_of_shows [Nonempty Stock] {M : Market P Stock} {earned cost paid : ℝ} (shown : Shows M earned cost)
    (much : earned ≤ paid * cost) : ∫ ω, M.tradedProfit paid M.oldReturn ω ∂P ≤ 0 := by
  obtain ⟨scale, positive, profit, full⟩ := shown
  have several : (1 : ℝ) ≤ Fintype.card Stock := Nat.one_le_cast.mpr Fintype.card_pos
  have bounce : 0 ≤ M.bounce := mul_nonneg (sub_nonneg.2 ((div_le_one (by linarith)).2 several))
    (average_nonneg fun i => by positivity)
  by_contra! gains
  rw [pays_iff, profit, full] at gains
  nlinarith [mul_le_mul_of_nonneg_left much positive.le]

-- measured: costs[Years = Sample][earned %]
/-- Losers minus winners in the sample, per month and before costs, in percent. -/
noncomputable def earnedInSample : ℝ := 2.8879
-- measured: costs[Years = Sample][cost %]
/-- Cost of the same trades with the spreads of Chen and Velikov, in percent. -/
noncomputable def costInSample : ℝ := 3.92824
-- measured: costs[Years = Later][earned %]
noncomputable def earnedLater : ℝ := 2.06423
-- measured: costs[Years = Later][cost %]
noncomputable def costLater : ℝ := 4.69729
-- measured: costs[Years = 2001–2017][earned %]
/-- The same since prices have been quoted in cents. -/
noncomputable def earnedInCents : ℝ := 1.54037
-- measured: costs[Years = 2001–2017][cost %]
noncomputable def costInCents : ℝ := 2.38603

/-- **The spread decided, already in the sample.** Take a market of the model that shows the measured profit and cost. The trade loses,
or at best gains nothing, on average for whoever pays 74% of the spreads or more in the sample, 44% or more in 1988–2017, and 65% or
more in 2001–2017. Below these parts it can pay, but need not: the bounce is still in the measured profit. -/
theorem the_spread_decided [Nonempty Stock] (M : Market P Stock) (paid : ℝ) :
    (Shows M earnedInSample costInSample → 0.74 ≤ paid → ∫ ω, M.tradedProfit paid M.oldReturn ω ∂P ≤ 0)
      ∧ (Shows M earnedLater costLater → 0.44 ≤ paid → ∫ ω, M.tradedProfit paid M.oldReturn ω ∂P ≤ 0)
      ∧ (Shows M earnedInCents costInCents → 0.65 ≤ paid → ∫ ω, M.tradedProfit paid M.oldReturn ω ∂P ≤ 0) := by
  refine ⟨fun shown much => loses_of_shows shown ?_, fun shown much => loses_of_shows shown ?_,
    fun shown much => loses_of_shows shown ?_⟩
  · unfold earnedInSample costInSample; linarith
  · unfold earnedLater costLater; linarith
  · unfold earnedInCents costInCents; linarith

/-! ### Such a market exists -/

/-- Two stocks with a spread of one. The stock `false` moves two up or down in the first month and gives `back` times this
coin back in the second. Nothing else moves but the sides of the trades. -/
noncomputable def reversingMarket (back : ℝ) : Market (fair Bool) Bool where
  mean _ := 0
  share := 1
  spread _ := 1
  news s i ω := match s, i with
    | .early, false => 2 * face (ω (.inr .early, false))
    | .second, false => -back * face (ω (.inr .early, false))
    | _, _ => 0
  side t i ω := face (ω (.inl t, i))
  share_nonneg := zero_le_one
  spread_nonneg _ := zero_le_one
  news_mem _ _ := MemLp.of_discrete
  news_mean s i := integral_of_turned (.inr .early, false) _ fun ω ω' here _ => by
    cases s <;> cases i <;> simp only [here, face_not] <;> ring
  side_measurable _ _ := .of_discrete
  side_values t i ω := by cases ω (.inl t, i) <;> simp [face]
  side_mean t i := integral_of_turned (.inl t, i) _ fun ω ω' here _ => by rw [here, face_not]
  side_news t i s j := integral_of_turned (.inl t, i) _ fun ω ω' here others => by
    cases s <;> cases j <;> simp only [here, others (.inr .early, false) (by simp), face_not] <;> ring
  side_side t i u j different := integral_of_turned (.inl t, i) _ fun ω ω' here others => by
    rw [here, others (.inl u, j) fun same => different (by simpa using same.symm), face_not]; ring

/-- The assumptions can hold together: some market of the model shows any given pair of profit and cost, so also the measured ones. -/
theorem some_market_shows (earned : ℝ) {cost : ℝ} (costly : 0 < cost) :
    Shows (reversingMarket (2 * (earned / cost) - 1 / 4)) earned cost := by
  set back := 2 * (earned / cost) - 1 / 4 with hback
  let M := reversingMarket back
  have full : M.fullCost = 1 := by
    let rest : Coins Bool → ℝ := fun ω => (face (ω (.inl .turn, false)) - face (ω (.inl .start, false))
      - face (ω (.inl .turn, true)) + face (ω (.inl .start, true))) / 4
    have size (i : Bool) (ω : Coins Bool) :
        |Market.holding M.oldReturn i ω| = 1 + face (ω (.inr .early, false)) * rest ω := by
      have shape : Market.holding M.oldReturn i ω = (if i then 1 else -1) * (face (ω (.inr .early, false)) + rest ω) := by
        simp only [Market.holding, average, M.oldReturn_eq, Market.jump, Fintype.sum_bool, Fintype.card_bool, rest]
        cases i <;> simp only [M, reversingMarket] <;> norm_num <;> ring
      have sign (b : Bool) : -1 ≤ face b ∧ face b ≤ 1 := by cases b <;> norm_num [face]
      have low : -1 ≤ rest ω ∧ rest ω ≤ 1 := by
        have a := sign (ω (.inl .turn, false))
        have b := sign (ω (.inl .start, false))
        have c := sign (ω (.inl .turn, true))
        have d := sign (ω (.inl .start, true))
        constructor <;> simp only [rest] <;> linarith [a.1, a.2, b.1, b.2, c.1, c.2, d.1, d.2]
      rw [shape, abs_mul]
      have one : |(if i then (1 : ℝ) else -1)| = 1 := by cases i <;> simp
      rw [one, one_mul]
      cases ω (.inr .early, false)
      · simp only [face, Bool.false_eq_true, ite_false]
        rw [abs_of_nonpos (by linarith [low.2])]; ring
      · simp only [face, ite_true]
        rw [abs_of_nonneg (by linarith [low.1])]; ring
    have zero : ∫ ω, face (ω (.inr .early, false)) * rest ω ∂fair Bool = 0 :=
      integral_of_turned (.inr .early, false) _ fun ω ω' here others => by
        simp only [rest]
        rw [here, others (.inl .turn, false) (by simp), others (.inl .start, false) (by simp),
          others (.inl .turn, true) (by simp), others (.inl .start, true) (by simp), face_not]
        ring
    have mean (i : Bool) : ∫ ω, |Market.holding M.oldReturn i ω| ∂fair Bool = 1 := by
      simp only [size]
      rw [integral_add .of_finite .of_finite, zero]
      simp
    have spread (i : Bool) : M.spread i = 1 := rfl
    simp only [Market.fullCost, mean, average, Fintype.sum_bool, Fintype.card_bool, spread]
    norm_num
  have reversal : M.trueReversal = back / 2 := by
    have value (ω : Coins Bool) : across (fun i => M.news .second i ω) (fun i => M.news .early i ω + M.news .lastDay i ω) = -(back / 2) := by
      simp only [across, average, Fintype.sum_bool, Fintype.card_bool, M, reversingMarket]
      cases ω (.inr .early, false) <;> norm_num [face] <;> ring
    simp only [Market.trueReversal, value]
    simp
  have bounce : M.bounce = 1 / 8 := by
    simp only [Market.bounce, average, Fintype.sum_bool, Fintype.card_bool, M, reversingMarket]
    norm_num
  have same_mean : across M.mean M.mean = 0 := by simp [M, reversingMarket, across, average]
  refine ⟨1 / cost, by positivity, ?_, ?_⟩
  · change ∫ ω, M.recordedProfit M.oldReturn ω ∂fair Bool = _
    rw [recorded_profit, bounce, reversal, same_mean, hback]
    ring
  · change M.fullCost = _
    rw [full]
    field_simp

/-! ### Closing the bet early -/

-- measured: days[Trading days = First][Later %]
/-- Gain of the first trading day of the month since 1988, in percent. -/
noncomputable def firstDay : ℝ := 0.9732
-- measured: days[Trading days = 2nd to 5th][Later %]
noncomputable def restOfWeek : ℝ := 0.557561
-- measured: days[Trading days = 6th to 10th][Later %]
noncomputable def secondWeek : ℝ := 0.0373749
-- measured: days[Trading days = 11th to last][Later %]
noncomputable def restOfMonth : ℝ := -0.255807

/-- The numbers of trading days after which the results show what the bet has gained; at `0` it has gained nothing. -/
def measured (last : ℕ) : Finset ℕ := {0, 1, 5, 10, last}

/-- **Closing early does not get around the spread.** `gain d` is the average gain of the trading day `d + 1` since 1988, with any values
that add up to the four measured stretches. If closing after some day covered a round trip even at the lower cost of 2001–2017, then that
day is not a measured one: closing after the 1st, 5th, 10th or last day does not pay. The bet would then have gained more than 0.81%
since the measured moment just before and lost more than 0.81% by the one just after, a peak that the measured stretches hide. -/
theorem closing_early_needs_a_hidden_peak (gain : ℕ → ℝ) {last : ℕ} (long : 10 < last)
    (first : ∑ d ∈ range 1, gain d = firstDay) (week : ∑ d ∈ Ico 1 5, gain d = restOfWeek)
    (second : ∑ d ∈ Ico 5 10, gain d = secondWeek) (rest : ∑ d ∈ Ico 10 last, gain d = restOfMonth)
    {day : ℕ} (close : day ≤ last) (pays : costInCents < ∑ d ∈ range day, gain d) :
    day ∉ measured last ∧ ∃ before ∈ measured last, ∃ after ∈ measured last, before < day ∧ day < after
      ∧ (∀ moment ∈ measured last, moment ≤ before ∨ after ≤ moment)
      ∧ 0.81 < ∑ d ∈ Ico before day, gain d ∧ ∑ d ∈ Ico day after, gain d < -0.81 := by
  have total (a b : ℕ) (h : a ≤ b) := sum_range_add_sum_Ico gain h
  have at1 : ∑ d ∈ range 1, gain d = 0.9732 := first
  have at5 : ∑ d ∈ range 5, gain d = 1.530761 := by
    have := total 1 5 (by norm_num); rw [first, week] at this; rw [← this]; norm_num [firstDay, restOfWeek]
  have at10 : ∑ d ∈ range 10, gain d = 1.5681359 := by
    have := total 5 10 (by norm_num); rw [at5, second] at this; rw [← this]; norm_num [secondWeek]
  have atLast : ∑ d ∈ range last, gain d = 1.3123289 := by
    have := total 10 last long.le; rw [at10, rest] at this; rw [← this]; norm_num [restOfMonth]
  have peak {before after : ℕ} {x y : ℝ} (hx : ∑ d ∈ range before, gain d = x) (hy : ∑ d ∈ range after, gain d = y)
      (lowx : x ≤ 1.5681359) (lowy : y ≤ 1.5681359) (b : before ≤ day) (a : day ≤ after)
      (first : before ∈ measured last) (next : after ∈ measured last)
      (none : ∀ moment ∈ measured last, moment ≤ before ∨ after ≤ moment) :
      day ∉ measured last ∧ ∃ before ∈ measured last, ∃ after ∈ measured last, before < day ∧ day < after
        ∧ (∀ moment ∈ measured last, moment ≤ before ∨ after ≤ moment)
        ∧ 0.81 < ∑ d ∈ Ico before day, gain d ∧ ∑ d ∈ Ico day after, gain d < -0.81 := by
    unfold costInCents at pays
    have up := total before day b
    have down := total day after a
    have later : before < day := lt_of_le_of_ne b (by rintro rfl; linarith)
    have sooner : day < after := lt_of_le_of_ne a (by rintro rfl; linarith)
    exact ⟨fun here => by have := none day here; omega, before, first, after, next, later, sooner, none, by linarith, by linarith⟩
  rcases le_total day 1 with h1 | h1
  · exact peak (x := 0) (by simp) at1 (by norm_num) (by norm_num) (Nat.zero_le _) h1
      (by simp [measured]) (by simp [measured]) (by simp only [measured, mem_insert, mem_singleton]; omega)
  rcases le_total day 5 with h5 | h5
  · exact peak at1 at5 (by norm_num) (by norm_num) h1 h5
      (by simp [measured]) (by simp [measured]) (by simp only [measured, mem_insert, mem_singleton]; omega)
  rcases le_total day 10 with h10 | h10
  · exact peak at5 at10 (by norm_num) (by norm_num) h5 h10
      (by simp [measured]) (by simp [measured]) (by simp only [measured, mem_insert, mem_singleton]; omega)
  · exact peak at10 atLast (by norm_num) (by norm_num) h10 close
      (by simp [measured]) (by simp [measured]) (by simp only [measured, mem_insert, mem_singleton]; omega)

end ShortTermReversalOutcome
