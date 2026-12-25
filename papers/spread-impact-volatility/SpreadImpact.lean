module

public import Common
public import Mathlib.Probability.Martingale.Basic

/-!
# Wyart, Bouchaud, Kockelkoren, Potters and Vettorazzo (2008): when is the spread as wide as the impact demands?

Trades come one after the other, `i = 0, 1, 2, …`. Trade `i` takes place at `price i`: the ask when its market order buys, the bid when it sells.
The mid-price just before it is `mid i`. The paper argues that nobody may earn by waiting with limit orders or by copying market orders,
and gets the line `S = 2 R₁ / (1 - C₁)`, where `R₁` is the move of the mid-price caused by one trade and `C₁` says how often a buyer follows
a buyer. It derives the line for one family of market makers and with approximations.

Here the argument is exact and for all rules at once. A trader may deal at the price of any trade, on either side, and use everything known
by then. No rule earns on average **if and only if** the prices of trades are a martingale: the best forecast of the price of the next trade
is the price of this one (`nobody_earns_iff`). Then the spread stands on the paper's line, not only for the next trade but
for every number of trades (`spread_on_the_line`), also when it changes from trade to trade. The gain of the paper's market maker is the distance
from that line, and a fee moves the line up by twice the fee (`earns_after_fee_iff`).

Real markets break one assumption: that anybody may deal at the price of any trade. In fact one must have been waiting there, first in a queue, or
pay the other side of the spread. This is what leaves room between the lines of the paper's Figure 2.
-/

@[expose] public section

open MeasureTheory Finset

namespace SpreadImpact

variable {Ω : Type*} {all : MeasurableSpace Ω}

/-! ### Trading at the prices of trades -/

/-- The cash of a trader who holds `hold i` units after trade `i` and gets there by dealing the difference at the price of that trade. -/
def cash (price hold : ℕ → Ω → ℝ) : ℕ → Ω → ℝ
  | 0, ω => -(hold 0 ω * price 0 ω)
  | n + 1, ω => cash price hold n ω - (hold (n + 1) ω - hold n ω) * price (n + 1) ω

/-- What they own after trade `n`, the position valued at the price of that trade. They began with nothing. -/
def worth (price hold : ℕ → Ω → ℝ) (n : ℕ) (ω : Ω) : ℝ := cash price hold n ω + hold n ω * price n ω

/-- What they have earned is the sum of the moves of the price of trades, each times what they held at that time. -/
theorem worth_eq (price hold : ℕ → Ω → ℝ) (n : ℕ) (ω : Ω) :
    worth price hold n ω = ∑ i ∈ range n, hold i ω * (price (i + 1) ω - price i ω) := by
  induction n with
  | zero => simp [worth, cash]
  | succ n step =>
    rw [sum_range_succ, ← step]
    simp only [worth, cash]
    ring

/-- A rule may use everything known at trade `i`, that trade included, and holds a bounded number of units. Such rules are: waiting with
limit orders, copying market orders, and any mixture of the two that depends on the whole past. -/
structure Rule (known : Filtration ℕ all) (hold : ℕ → Ω → ℝ) : Prop where
  uses_the_past : StronglyAdapted known hold
  bounded : ∀ i, ∃ c, ∀ ω, |hold i ω| ≤ c

variable {P : Measure Ω} [IsProbabilityMeasure P] {known : Filtration ℕ all} {price : ℕ → Ω → ℝ}

omit [IsProbabilityMeasure P] in
theorem held_integrable {hold : Ω → ℝ} {move : Ω → ℝ} {i : ℕ} (measurable : StronglyMeasurable[known i] hold)
    (bounded : ∃ c, ∀ ω, |hold ω| ≤ c) (integrable : Integrable move P) : Integrable (fun ω => hold ω * move ω) P := by
  obtain ⟨c, hc⟩ := bounded
  exact integrable.bdd_mul (measurable.mono (known.le i)).aestronglyMeasurable (Filter.Eventually.of_forall hc)

/-- In a martingale nothing that is known now is related to the move of the price from now to any later trade. -/
theorem past_says_nothing (fair : Martingale price known P) {hold : Ω → ℝ} {i : ℕ} (n : ℕ) (measurable : StronglyMeasurable[known i] hold)
    (bounded : ∃ c, ∀ ω, |hold ω| ≤ c) : ∫ ω, hold ω * (price (i + n) ω - price i ω) ∂P = 0 := by
  have move : Integrable (price (i + n) - price i) P := (fair.integrable _).sub (fair.integrable _)
  have zero : P[price (i + n) - price i | known i] =ᵐ[P] 0 := by
    filter_upwards [condExp_sub (fair.integrable (i + n)) (fair.integrable i) (known i), fair.condExp_ae_eq (Nat.le_add_right i n),
      fair.condExp_ae_eq (le_refl i)] with ω a b c
    rw [a, Pi.sub_apply, b, c, sub_self, Pi.zero_apply]
  have pull := condExp_mul_of_stronglyMeasurable_left (μ := P) (m := known i) measurable
    (held_integrable measurable bounded move) move
  calc ∫ ω, hold ω * (price (i + n) ω - price i ω) ∂P = ∫ ω, (P[hold * (price (i + n) - price i) | known i]) ω ∂P :=
        (integral_condExp (known.le i)).symm
    _ = ∫ ω, (0 : ℝ) ∂P := by
        refine integral_congr_ae ?_
        filter_upwards [pull, zero] with ω a b
        rw [a, Pi.mul_apply, b, Pi.zero_apply, mul_zero]
    _ = 0 := by simp

/-- **Nobody earns if and only if the prices of trades are a martingale.** This covers all rules that deal at the price of a trade and know no
more than the past, after any number of trades and with any distribution of prices. -/
theorem nobody_earns_iff (seen : StronglyAdapted known price) (integrable : ∀ i, Integrable (price i) P) :
    (∀ hold, Rule known hold → ∀ n, ∫ ω, worth price hold n ω ∂P ≤ 0) ↔ Martingale price known P := by
  have step (hold : ℕ → Ω → ℝ) (rule : Rule known hold) (i : ℕ) :
      Integrable (fun ω => hold i ω * (price (i + 1) ω - price i ω)) P :=
    held_integrable (rule.uses_the_past i) (rule.bounded i) ((integrable _).sub (integrable _))
  constructor
  · intro nobody
    refine martingale_of_setIntegral_eq_succ seen integrable fun i s hs => ?_
    -- the rule that holds `sign` units from trade `i` to the next one whenever the event `s` has happened
    have gain (sign : ℝ) : sign * ∫ ω in s, (price (i + 1) ω - price i ω) ∂P ≤ 0 := by
      let hold : ℕ → Ω → ℝ := fun j => if j = i then s.indicator fun _ => sign else 0
      have rule : Rule known hold := by
        constructor
        · intro j
          by_cases h : j = i
          · subst h
            simpa [hold] using stronglyMeasurable_const.indicator hs
          · have : hold j = 0 := by simp [hold, h]
            rw [this]
            exact stronglyMeasurable_zero
        · intro j
          refine ⟨|sign|, fun ω => ?_⟩
          by_cases h : j = i
          · by_cases w : ω ∈ s <;> simp [hold, h, w]
          · simp [hold, h]
      have total := nobody hold rule (i + 1)
      simp only [worth_eq] at total
      rw [integral_finsetSum _ fun j _ => step hold rule j, sum_range_succ, sum_eq_zero, zero_add] at total
      · rw [← integral_const_mul, ← integral_indicator (known.le i s hs)]
        refine le_of_eq_of_le (integral_congr_ae (Filter.Eventually.of_forall fun ω => ?_)) total
        by_cases w : ω ∈ s <;> simp [hold, w]
      · intro j hj
        have : j ≠ i := (mem_range.1 hj).ne
        simp [hold, this]
    have up := gain 1
    have down := gain (-1)
    rw [integral_sub (integrable _).integrableOn (integrable _).integrableOn] at up down
    linarith
  · intro fair hold rule n
    simp only [worth_eq]
    rw [integral_finsetSum _ fun i _ => step hold rule i]
    exact (sum_eq_zero fun i _ => past_says_nothing fair 1 (rule.uses_the_past i) (rule.bounded i)).le

/-! ### The line of the paper -/

/-- The trades of the paper: buyers (1) pay half of the spread above the mid-price just before their trade, sellers (-1) get as much less. The
sizes may be anything, the spread may change from trade to trade, and so may everything that moves the mid-price. -/
structure Tape (P : Measure Ω) (price side mid value spread : ℕ → Ω → ℝ) : Prop where
  either : ∀ i ω, side i ω = 1 ∨ side i ω = -1
  measurable : ∀ i, Measurable (side i)
  sized : ∀ i, Measurable (value i)
  bounded : ∀ i, ∃ c, ∀ ω, |value i ω| ≤ c
  traded : ∀ i, 0 < ∫ ω, value i ω ∂P
  integrable : ∀ i, Integrable (price i) P
  spread_integrable : ∀ i, Integrable (spread i) P
  wide : ∀ i, 0 < ∫ ω, value i ω * spread i ω ∂P
  crossing : ∀ i ω, price i ω = mid i ω + side i ω * (spread i ω / 2)

/-- `⟨vS⟩/⟨v⟩`: the average spread before trade `i`, weighted by its value. -/
noncomputable def width (P : Measure Ω) (value spread : ℕ → Ω → ℝ) (i : ℕ) : ℝ := (∫ ω, value i ω * spread i ω ∂P) / ∫ ω, value i ω ∂P

/-- `Rₙ`: how far the mid-price moves in the direction of trade `i` until just before the `n`-th trade after it, weighted by the value of trade `i`. -/
noncomputable def impact (P : Measure Ω) (side mid value : ℕ → Ω → ℝ) (i n : ℕ) : ℝ :=
  (∫ ω, value i ω * (side i ω * (mid (i + n) ω - mid i ω)) ∂P) / ∫ ω, value i ω ∂P

/-- `Cₙ`: the correlation of the side of trade `i` with that of the `n`-th trade after it, weighted by the value of trade `i`. -/
noncomputable def sameSide (P : Measure Ω) (side value : ℕ → Ω → ℝ) (i n : ℕ) : ℝ :=
  (∫ ω, value i ω * (side i ω * side (i + n) ω) ∂P) / ∫ ω, value i ω ∂P

/-- The same correlation, with every later trade counted in proportion to its spread. For a constant spread it is `Cₙ` (`givenBack_constant`). -/
noncomputable def givenBack (P : Measure Ω) (side value spread : ℕ → Ω → ℝ) (i n : ℕ) : ℝ :=
  (∫ ω, value i ω * (side i ω * side (i + n) ω) * spread (i + n) ω ∂P) / ∫ ω, value i ω * spread i ω ∂P

variable {side mid value spread : ℕ → Ω → ℝ}

omit [IsProbabilityMeasure P] in
theorem givenBack_constant (tape : Tape P price side mid value spread) {s : ℝ} (constant : ∀ i ω, spread i ω = s) (i n : ℕ) :
    width P value spread i = s ∧ givenBack P side value spread i n = sameSide P side value i n := by
  have whole := (tape.traded i).ne'
  have wide := (tape.wide i).ne'
  simp only [constant, integral_mul_const] at wide
  have := right_ne_zero_of_mul wide
  constructor
  · simp only [width, constant, integral_mul_const]
    field_simp
  · simp only [givenBack, sameSide, constant, integral_mul_const]
    field_simp

theorem Tape.value_integrable (tape : Tape P price side mid value spread) (i : ℕ) : Integrable (value i) P := by
  obtain ⟨c, hc⟩ := tape.bounded i
  exact Integrable.of_bound (tape.sized i).aestronglyMeasurable c (Filter.Eventually.of_forall hc)

omit [IsProbabilityMeasure P] in
theorem Tape.together_bounded (tape : Tape P price side mid value spread) (i j : ℕ) : ∃ c, ∀ ω, |value i ω * (side i ω * side j ω)| ≤ c := by
  obtain ⟨c, hc⟩ := tape.bounded i
  refine ⟨c, fun ω => ?_⟩
  rcases tape.either i ω with a | a <;> rcases tape.either j ω with b | b <;> simpa [a, b] using hc ω

omit [IsProbabilityMeasure P] in
/-- What is earned at the first trade less what is given back at the later one, summed over all paths. -/
theorem Tape.kept (tape : Tape P price side mid value spread) (i j : ℕ) :
    Integrable (fun ω => value i ω * spread i ω - value i ω * (side i ω * side (i + j) ω) * spread (i + j) ω) P
      ∧ ∫ ω, (value i ω * spread i ω - value i ω * (side i ω * side (i + j) ω) * spread (i + j) ω) ∂P
        = (∫ ω, value i ω ∂P) * (width P value spread i * (1 - givenBack P side value spread i j)) := by
  obtain ⟨c, hc⟩ := tape.bounded i
  obtain ⟨d, hd⟩ := tape.together_bounded i (i + j)
  have first : Integrable (fun ω => value i ω * spread i ω) P :=
    (tape.spread_integrable i).bdd_mul (tape.sized i).aestronglyMeasurable (Filter.Eventually.of_forall hc)
  have later : Integrable (fun ω => value i ω * (side i ω * side (i + j) ω) * spread (i + j) ω) P :=
    (tape.spread_integrable (i + j)).bdd_mul ((tape.sized i).mul ((tape.measurable i).mul (tape.measurable (i + j)))).aestronglyMeasurable
      (Filter.Eventually.of_forall hd)
  have whole := (tape.traded i).ne'
  have wide := (tape.wide i).ne'
  refine ⟨first.sub later, ?_⟩
  rw [integral_sub first later, width, givenBack]
  field_simp

/-- What the fast market maker deals: nothing when the next trade is on the same side, twice the amount when it is not. -/
theorem Tape.dealt (tape : Tape P price side mid value spread) (i j : ℕ) (fee : ℝ) :
    Integrable (fun ω => fee * (value i ω * (1 - side i ω * side (i + j) ω))) P
      ∧ ∫ ω, fee * (value i ω * (1 - side i ω * side (i + j) ω)) ∂P = (∫ ω, value i ω ∂P) * (fee * (1 - sameSide P side value i j)) := by
  obtain ⟨d, hd⟩ := tape.together_bounded i (i + j)
  have both : Integrable (fun ω => value i ω * (side i ω * side (i + j) ω)) P :=
    Integrable.of_bound ((tape.sized i).mul ((tape.measurable i).mul (tape.measurable (i + j)))).aestronglyMeasurable d
      (Filter.Eventually.of_forall hd)
  have shape : (fun ω => fee * (value i ω * (1 - side i ω * side (i + j) ω)))
      = fun ω => fee * (value i ω - value i ω * (side i ω * side (i + j) ω)) := by funext ω; ring
  have whole := (tape.traded i).ne'
  refine ⟨shape ▸ ((tape.value_integrable i).sub both).const_mul fee, ?_⟩
  rw [shape, integral_const_mul, integral_sub (tape.value_integrable i) both, sameSide]
  field_simp

omit [IsProbabilityMeasure P] in
theorem Tape.held_bounded (tape : Tape P price side mid value spread) (i : ℕ) : ∃ c, ∀ ω, |-(value i ω * side i ω)| ≤ c := by
  obtain ⟨c, hc⟩ := tape.bounded i
  refine ⟨c, fun ω => ?_⟩
  rcases tape.either i ω with h | h <;> simpa [h] using hc ω

omit [IsProbabilityMeasure P] in
theorem Tape.gain_integrable (tape : Tape P price side mid value spread) (i j : ℕ) :
    Integrable (fun ω => -(value i ω * side i ω) * (price j ω - price i ω)) P := by
  obtain ⟨c, hc⟩ := tape.held_bounded i
  exact ((tape.integrable j).sub (tape.integrable i)).bdd_mul ((tape.sized i).mul (tape.measurable i)).neg.aestronglyMeasurable
    (Filter.Eventually.of_forall hc)

omit [IsProbabilityMeasure P] in
/-- **The gain of the paper's market maker.** They stand on the other side of trade `i` and give the amount back at the price of the
`n`-th trade after it. What they keep of the spread, less the impact, is how far the price of trades came back, whatever moves the prices. -/
theorem maker_gain (tape : Tape P price side mid value spread) (i n : ℕ) :
    ∫ ω, -(value i ω * side i ω) * (price (i + n) ω - price i ω) ∂P
      = (∫ ω, value i ω ∂P) * (width P value spread i / 2 * (1 - givenBack P side value spread i n) - impact P side mid value i n) := by
  have square (ω : Ω) : side i ω * side i ω = 1 := by rcases tape.either i ω with h | h <;> simp [h]
  obtain ⟨kept, amount⟩ := tape.kept i n
  have point : (fun ω => value i ω * (side i ω * (mid (i + n) ω - mid i ω))) = fun ω =>
      1 / 2 * (value i ω * spread i ω - value i ω * (side i ω * side (i + n) ω) * spread (i + n) ω)
        - -(value i ω * side i ω) * (price (i + n) ω - price i ω) := by
    funext ω
    rw [tape.crossing, tape.crossing]
    linear_combination (value i ω * spread i ω / 2) * square ω
  have whole : (∫ ω, value i ω ∂P) ≠ 0 := (tape.traded i).ne'
  have moved : (∫ ω, value i ω ∂P) * impact P side mid value i n
      = 1 / 2 * ((∫ ω, value i ω ∂P) * (width P value spread i * (1 - givenBack P side value spread i n)))
        - ∫ ω, -(value i ω * side i ω) * (price (i + n) ω - price i ω) ∂P := by
    rw [impact, mul_div_cancel₀ _ whole, point, integral_sub (kept.const_mul _) (tape.gain_integrable i _), integral_const_mul, amount]
  linarith

/-- **The spread stands on the line at every horizon.** When no rule earns, `S = 2 Rₙ / (1 - Cₙ)` for every trade and every number of trades
`n` for which the side is not fixed in advance, also when the spread changes from trade to trade: then each later trade counts in `Cₙ` in
proportion to its spread. The paper has `n = 1`; its slow market maker is a large `n`. So the impact can grow only as fast as the correlation
of the sides falls: `Rₙ (1 - C₁) = R₁ (1 - Cₙ)`. -/
theorem spread_on_the_line (tape : Tape P price side mid value spread) (seen : StronglyAdapted known price) (heard : StronglyAdapted known side)
    (weighed : StronglyAdapted known value)
    (nobody : ∀ hold, Rule known hold → ∀ n, ∫ ω, worth price hold n ω ∂P ≤ 0) (i n : ℕ) :
    (givenBack P side value spread i n < 1 →
        width P value spread i = 2 * impact P side mid value i n / (1 - givenBack P side value spread i n))
      ∧ impact P side mid value i n * (1 - givenBack P side value spread i 1)
        = impact P side mid value i 1 * (1 - givenBack P side value spread i n) := by
  have fair := (nobody_earns_iff seen tape.integrable).1 nobody
  have line (k : ℕ) : impact P side mid value i k = width P value spread i / 2 * (1 - givenBack P side value spread i k) := by
    have gain := maker_gain tape i k
    have nothing := past_says_nothing (hold := fun ω => -(value i ω * side i ω)) fair k ((weighed i).mul (heard i)).neg (tape.held_bounded i)
    rw [nothing] at gain
    have := (mul_eq_zero.1 gain.symm).resolve_left (tape.traded i).ne'
    linarith
  refine ⟨fun open_side => ?_, by rw [line n, line 1]; ring⟩
  have : 1 - givenBack P side value spread i n ≠ 0 := by linarith
  rw [line n]
  field_simp

/-! ### The condition that decides between gain and loss -/

/-- The fast market makers of the paper take the other side of trade `i` and carry the amount to the next trade. If that one is on the same side,
they keep their position and deal nothing; if the side changes, they deal the amount twice, out and in again. They pay `fee` per unit
dealt. This is their result, summed over all paths. -/
noncomputable def fastMaker (P : Measure Ω) (price side value : ℕ → Ω → ℝ) (fee : ℝ) (i : ℕ) : ℝ :=
  ∫ ω, (-(value i ω * side i ω) * (price (i + 1) ω - price i ω) - fee * (value i ω * |side (i + 1) ω - side i ω|)) ∂P

/-- What decides between their gain and their loss when the spread may change: the average spread against the impact and the fees. -/
theorem earns_after_fee (tape : Tape P price side mid value spread) (fee : ℝ) (i : ℕ) (open_side : givenBack P side value spread i 1 < 1) :
    0 < fastMaker P price side value fee i
      ↔ 2 * (impact P side mid value i 1 + fee * (1 - sameSide P side value i 1)) / (1 - givenBack P side value spread i 1)
        < width P value spread i := by
  have turned (ω : Ω) : |side (i + 1) ω - side i ω| = 1 - side i ω * side (i + 1) ω := by
    rcases tape.either i ω with a | a <;> rcases tape.either (i + 1) ω with b | b <;> norm_num [a, b]
  obtain ⟨charged, bill⟩ := tape.dealt i 1 fee
  have result : fastMaker P price side value fee i = (∫ ω, value i ω ∂P) * (width P value spread i / 2 * (1 - givenBack P side value spread i 1)
      - (impact P side mid value i 1 + fee * (1 - sameSide P side value i 1))) := by
    simp only [fastMaker, turned]
    rw [integral_sub (tape.gain_integrable i _) charged, maker_gain tape i 1, bill]
    ring
  have positive : 0 < 1 - givenBack P side value spread i 1 := by linarith
  rw [result, mul_pos_iff_of_pos_left (tape.traded i), div_lt_iff₀ positive]
  constructor <;> intro h <;> linarith

/-- **They earn exactly when the spread is wider than two fees plus the line of the paper**, for a constant spread. The spread is nearly
constant where it is almost always one price step. The fee takes the place of the "processing costs" of older models. No assumption is made about
efficient prices, news or the flow of orders. -/
theorem earns_after_fee_iff {s : ℝ} (tape : Tape P price side mid value spread) (constant : ∀ i ω, spread i ω = s) (fee : ℝ) (i : ℕ)
    (open_side : sameSide P side value i 1 < 1) :
    0 < fastMaker P price side value fee i
      ↔ 2 * fee + 2 * impact P side mid value i 1 / (1 - sameSide P side value i 1) < s := by
  obtain ⟨average, same⟩ := givenBack_constant tape constant i 1
  have positive : 1 - sameSide P side value i 1 ≠ 0 := by linarith
  rw [earns_after_fee tape fee i (same ▸ open_side), average, same]
  have : 2 * (impact P side mid value i 1 + fee * (1 - sameSide P side value i 1)) / (1 - sameSide P side value i 1)
      = 2 * fee + 2 * impact P side mid value i 1 / (1 - sameSide P side value i 1) := by
    field_simp
    ring
  rw [this]

/-- Where half of the spread does not exceed the fee, waiting adds nothing, whatever the rule: a trader who only takes the waiting side, at spreads
and in amounts that may change from trade to trade, ends with no more than the position earned at mid-prices. This holds on every path and not only
on average. -/
theorem waiting_below_the_fee (price mid side hold : ℕ → Ω → ℝ) (half : ℕ → Ω → ℝ) (fee : ℝ) (either : ∀ i ω, side i ω = 1 ∨ side i ω = -1)
    (crossing : ∀ i ω, price i ω = mid i ω + side i ω * half i ω) (narrow : ∀ i ω, half i ω ≤ fee) (n : ℕ) (ω : Ω)
    (waits : ∀ i, (hold (i + 1) ω - hold i ω) * side (i + 1) ω ≤ 0) :
    worth price hold n ω - (hold n ω * (price n ω - mid n ω) - hold 0 ω * (price 0 ω - mid 0 ω))
        - fee * ∑ i ∈ range n, |hold (i + 1) ω - hold i ω| ≤ ∑ i ∈ range n, hold i ω * (mid (i + 1) ω - mid i ω) := by
  rw [worth_eq]
  induction n with
  | zero => simp
  | succ n step =>
    have amount : |hold (n + 1) ω - hold n ω| = -((hold (n + 1) ω - hold n ω) * side (n + 1) ω) := by
      rw [← abs_of_nonpos (waits n), abs_mul]
      rcases either (n + 1) ω with h | h <;> simp [h]
    have paid : |hold (n + 1) ω - hold n ω| * half (n + 1) ω ≤ |hold (n + 1) ω - hold n ω| * fee :=
      mul_le_mul_of_nonneg_left (narrow _ _) (abs_nonneg _)
    have here := crossing n ω
    have next := crossing (n + 1) ω
    rw [sum_range_succ, sum_range_succ, sum_range_succ]
    rw [here] at step
    have : |hold (n + 1) ω - hold n ω| * half (n + 1) ω = -((hold (n + 1) ω - hold n ω) * side (n + 1) ω) * half (n + 1) ω := by rw [amount]
    rw [next, here]
    nlinarith [step, paid, this]

/-! ### The assumptions can hold together -/

/-- Two coins. The first decides the first trade and the second the next one; each buyer lifts the price of trades by one and each seller
lowers it by one. The spread is 2, a trade moves the mid-price by 1, the first side says nothing about the second, and no rule earns. -/
example : ∃ (P : Measure (Bool × Bool)) (_ : IsProbabilityMeasure P) (known : Filtration ℕ (inferInstance : MeasurableSpace (Bool × Bool)))
    (price side mid value : ℕ → Bool × Bool → ℝ), Tape P price side mid value (fun _ _ => 2) ∧ StronglyAdapted known side ∧ StronglyAdapted known price
      ∧ StronglyAdapted known value ∧ (∀ hold, Rule known hold → ∀ n, ∫ ω, worth price hold n ω ∂P ≤ 0) ∧ impact P side mid value 0 1 = 1 ∧ sameSide P side value 0 1 = 0 := by
  let P : Measure (Bool × Bool) := (4 : ENNReal)⁻¹ • Measure.count
  let coin : Bool → ℝ := fun b => if b then 1 else -1
  have mean (f : Bool × Bool → ℝ) : ∫ ω, f ω ∂P = (f (true, true) + f (true, false) + f (false, true) + f (false, false)) / 4 := by
    simp [P, integral_smul_measure, integral_count, Fintype.sum_prod_type]
    ring
  have : IsProbabilityMeasure P := ⟨by simp [P, ENNReal.inv_mul_cancel]⟩
  let known : Filtration ℕ (inferInstance : MeasurableSpace (Bool × Bool)) := {
    seq := fun i => if i = 0 then MeasurableSpace.comap Prod.fst inferInstance else inferInstance
    mono' := fun i j h => by
      by_cases a : i = 0
      · by_cases b : j = 0
        · simp [a, b]
        · simpa [a, b] using measurable_fst.comap_le
      · have b : j ≠ 0 := by omega
        simp [a, b]
    le' := fun i => by
      by_cases a : i = 0
      · simpa [a] using measurable_fst.comap_le
      · simp [a] }
  let side : ℕ → Bool × Bool → ℝ := fun i ω => if i = 0 then coin ω.1 else coin ω.2
  let price : ℕ → Bool × Bool → ℝ := fun i ω => if i = 0 then coin ω.1 else coin ω.1 + coin ω.2
  let mid : ℕ → Bool × Bool → ℝ := fun i ω => price i ω - side i ω
  have first : StronglyMeasurable[MeasurableSpace.comap Prod.fst inferInstance] fun ω : Bool × Bool => coin ω.1 :=
    ((measurable_of_countable coin).comp (comap_measurable Prod.fst)).stronglyMeasurable
  have adapted (f g : Bool × Bool → ℝ) (hf : StronglyMeasurable[MeasurableSpace.comap Prod.fst inferInstance] f) :
      StronglyAdapted known fun i ω => if i = 0 then f ω else g ω := by
    intro i
    by_cases a : i = 0
    · subst a; exact hf
    · have whole : known i = (inferInstance : MeasurableSpace (Bool × Bool)) := by simp [known, a]
      simp only [a, ite_false]
      rw [whole]
      exact (measurable_of_countable g).stronglyMeasurable
  refine ⟨P, inferInstance, known, price, side, mid, fun _ _ => 1, ⟨fun i ω => ?_, fun i => measurable_of_countable _, fun _ => measurable_const,
      fun _ => ⟨1, by simp⟩, by simp, fun i => .of_finite, fun i => .of_finite, by simp, fun i ω => ?_⟩,
    adapted _ _ first, adapted _ _ first, fun _ => stronglyMeasurable_const, (nobody_earns_iff (adapted _ _ first) fun i => .of_finite).2 ?_, ?_, ?_⟩
  · rcases ω with ⟨a, b⟩
    cases a <;> cases b <;> by_cases h : i = 0 <;> simp [side, coin, h]
  · simp [mid]
  · refine martingale_of_setIntegral_eq_succ (adapted _ _ first) (fun i => .of_finite) fun i s hs => ?_
    by_cases h : i = 0
    · subst h
      obtain ⟨t, -, rfl⟩ : MeasurableSet[MeasurableSpace.comap Prod.fst inferInstance] s := hs
      rw [← integral_indicator (Set.toFinite _).measurableSet, ← integral_indicator (Set.toFinite _).measurableSet, mean, mean]
      by_cases a : true ∈ t <;> by_cases b : false ∈ t <;> simp [Set.indicator, a, b, coin]
    · simp [h]
  · rw [impact, mean, mean]; norm_num [mid, price, side, coin]
  · rw [sameSide, mean, mean]; norm_num [side, coin]

end SpreadImpact
