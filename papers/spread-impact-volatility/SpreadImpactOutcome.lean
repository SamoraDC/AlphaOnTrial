module

public import Common
public import SpreadImpact

/-!
# Wyart and others (2008) on another market: why the spread can stay far below the line

The paper compares waiting with doing nothing: a limit order costs `R₁ / (1 - C₁) - S / 2` (its equations 11 and 13; equation 14 of the arXiv
version prints twice the first term, which does not follow from them). Where this cost is zero the spread stands on the line
`S = 2 R₁ / (1 - C₁)`. Somebody who has to trade anyway compares waiting with something else: a market order, which costs half a spread and the fee
of a taker. So there are two lines. Below the upper one market making loses; above the lower one everybody who must trade still prefers to wait.
Between them market makers leave and whoever must trade still waits. Who sends the market orders then, and whether the spread stays there, is not
proved.

The first theorem is for any distribution of prices and fills, the second finds the two lines in the market of the paper, and the last two put our
numbers in. All amounts are in basis points of the price.
-/

@[expose] public section

open MeasureTheory SpreadImpact

namespace SpreadImpactOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {Q : Measure Ω}

/-- What a buyer pays above the mid-price of the start. They wait at the bid; if nobody sells to them, they buy at the market when their time is
over. `move` is the rise of the mid-price until then, `half` the half-spread earned at a fill, `take` what a market order pays above the mid-price
before fees: half of the spread for a small order, more for one that eats through several prices. For a seller all signs are reversed. -/
noncomputable def waiting (filled : Set Ω) (move : Ω → ℝ) (half take maker taker : ℝ) (ω : Ω) : ℝ :=
  open Classical in if ω ∈ filled then maker - half else move ω + take + taker

/-- How far the mid-price has gone against a filled order, on average over the fills. -/
noncomputable def against (Q : Measure Ω) (filled : Set Ω) (move : Ω → ℝ) : ℝ := (∫ ω in filled, -move ω ∂Q) / Q.real filled

/-- **Whoever has to trade waits although a filled order loses.** The first part is the cost of waiting: the cost of a market order, plus the rise that
the buyer expects, less the chance of a fill times what a fill saves. The second part is the choice of a buyer without a view of the next move: they
wait exactly when the loss of a filled order (the move against it less the half-spread) plus the maker's fee is less than the cost of a market order
with its fee. The chance of a fill decides how much they save, not whether they save.

Nothing is assumed about how fills and moves are related. It is assumed that a market order costs as much at the end of the wait as at its start. -/
theorem who_must_trade_waits_iff [IsProbabilityMeasure Q] {filled : Set Ω} {move : Ω → ℝ} (filled_set : MeasurableSet filled)
    (move_int : Integrable move Q) (some_fills : 0 < Q.real filled) (half take maker taker : ℝ) :
    ∫ ω, waiting filled move half take maker taker ω ∂Q
        = take + taker + ∫ ω, move ω ∂Q - Q.real filled * (take + taker - (against Q filled move - half + maker))
      ∧ (∫ ω, move ω ∂Q = 0 → (∫ ω, waiting filled move half take maker taker ω ∂Q < take + taker
        ↔ against Q filled move - half + maker < take + taker)) := by
  classical
  have shape : waiting filled move half take maker taker
      = fun ω => (move ω + (take + taker)) + filled.indicator (fun ω => -move ω + (maker - half - take - taker)) ω := by
    funext ω
    by_cases h : ω ∈ filled
    · simp [waiting, h]; ring
    · simp [waiting, h]; ring
  have part : Integrable (fun ω => -move ω + (maker - half - take - taker)) Q := move_int.neg.add (integrable_const _)
  have share : ∫ ω in filled, -move ω ∂Q = Q.real filled * against Q filled move := by
    rw [against]; field_simp
  have total : ∫ ω, waiting filled move half take maker taker ω ∂Q
      = take + taker + ∫ ω, move ω ∂Q - Q.real filled * (take + taker - (against Q filled move - half + maker)) := by
    rw [shape, integral_add (f := fun ω => move ω + (take + taker)) (move_int.add (integrable_const _)) (part.indicator filled_set),
      integral_add move_int (integrable_const _), integral_indicator filled_set,
      integral_add (f := fun ω => -move ω) move_int.neg.integrableOn (integrable_const _), share]
    simp
    ring
  refine ⟨total, fun no_view => ?_⟩
  rw [total, no_view, add_zero, sub_lt_self_iff, mul_pos_iff_of_pos_left some_fills, sub_pos]

variable {Ω' : Type*} {all : MeasurableSpace Ω'} {P : Measure Ω'} [IsProbabilityMeasure P] {price side mid value spread : ℕ → Ω' → ℝ}

/-- The line of the paper, `2 R₁ / (1 - C₁)`. -/
noncomputable def line (P : Measure Ω') (side mid value : ℕ → Ω' → ℝ) (i : ℕ) : ℝ :=
  2 * impact P side mid value i 1 / (1 - sameSide P side value i 1)

/-- **Two lines: market making ends at the upper one, waiting at the lower one.** The trades are those of the paper, with a
constant spread `s`. `average` says that the price moves against a filled order of somebody who must trade by `R₁ / (1 - C₁)`, the move of the
paper's equations 11 and 13. `no_view` says that they do not know where the price goes. Then

1. the fast market maker of the paper earns exactly when the spread is above the line plus two maker's fees;
2. whoever must trade waits exactly when it is above **half** of the line less the difference of the two fees;
3. the second border is below the first exactly when half of the line plus the two fees is above zero;
4. where half of the line is not above the difference of the fees, every spread is wide enough for them, however small it is.

So market making ends below the line and waiting does not. -/
theorem two_lines [IsProbabilityMeasure Q] {s : ℝ} (tape : Tape P price side mid value spread) (constant : ∀ i ω, spread i ω = s) (i : ℕ)
    (open_side : sameSide P side value i 1 < 1) {filled : Set Ω} {move : Ω → ℝ} (filled_set : MeasurableSet filled)
    (move_int : Integrable move Q) (some_fills : 0 < Q.real filled) (no_view : ∫ ω, move ω ∂Q = 0)
    (average : against Q filled move = impact P side mid value i 1 / (1 - sameSide P side value i 1)) (maker taker : ℝ) :
    (0 < fastMaker P price side value maker i ↔ line P side mid value i + 2 * maker < s)
      ∧ (∫ ω, waiting filled move (s / 2) (s / 2) maker taker ω ∂Q < s / 2 + taker
        ↔ line P side mid value i / 2 - (taker - maker) < s)
      ∧ (line P side mid value i / 2 - (taker - maker) < line P side mid value i + 2 * maker
        ↔ 0 < line P side mid value i / 2 + maker + taker)
      ∧ (line P side mid value i / 2 ≤ taker - maker → ∫ ω, waiting filled move (s / 2) (s / 2) maker taker ω ∂Q < s / 2 + taker) := by
  have half_line : against Q filled move = line P side mid value i / 2 := by rw [average, line]; ring
  have waits : ∫ ω, waiting filled move (s / 2) (s / 2) maker taker ω ∂Q < s / 2 + taker
      ↔ line P side mid value i / 2 - (taker - maker) < s := by
    rw [(who_must_trade_waits_iff filled_set move_int some_fills _ _ maker taker).2 no_view, half_line]
    constructor <;> intro h <;> linarith
  have wide : 0 < s := by
    have total := tape.wide i
    simp only [constant, integral_mul_const] at total
    exact (mul_pos_iff_of_pos_left (tape.traded i)).1 total
  refine ⟨?_, waits, ?_, fun small => waits.2 (by linarith)⟩
  · rw [earns_after_fee_iff tape constant maker i open_side, line, add_comm]
  · constructor <;> intro h <;> linarith

/-! ### Our market -/

/-- Fees of a regular client of Bybit since August 2023 (`catalogue/fees.csv`, with sources): not a measurement. In the first weeks of the later
days the fee of a maker was at most this one and that of a taker at least this one. -/
noncomputable def makerFee : ℝ := 2
noncomputable def takerFee : ℝ := 5.5

-- measured: level.after_sample.estimate
/-- The quoted spread in percent of the line, average of eight contracts and 86 days. -/
noncomputable def level : ℝ := 26.397

/-- **What a spread at 26% of its line means.** In the paper's market with such a spread, the fast market maker does not earn, neither with a fee nor
without one. But at the fees of a regular client whoever must trade without a view of the next move goes on waiting as long as the line is not above
14.8 basis points. -/
theorem at_a_quarter_of_the_line [IsProbabilityMeasure Q] {s : ℝ} (tape : Tape P price side mid value spread) (constant : ∀ i ω, spread i ω = s)
    (i : ℕ) (open_side : sameSide P side value i 1 < 1) (stands : s = level / 100 * line P side mid value i)
    {filled : Set Ω} {move : Ω → ℝ} (filled_set : MeasurableSet filled) (move_int : Integrable move Q) (some_fills : 0 < Q.real filled)
    (no_view : ∫ ω, move ω ∂Q = 0)
    (average : against Q filled move = impact P side mid value i 1 / (1 - sameSide P side value i 1)) :
    (∀ fee : ℝ, 0 ≤ fee → ¬ 0 < fastMaker P price side value fee i)
      ∧ (line P side mid value i ≤ 14.8 →
        ∫ ω, waiting filled move (s / 2) (s / 2) makerFee takerFee ω ∂Q < s / 2 + takerFee) := by
  have wide : 0 < s := by
    have total := tape.wide i
    simp only [constant, integral_mul_const] at total
    exact (mul_pos_iff_of_pos_left (tape.traded i)).1 total
  rw [level] at stands
  have positive : 0 < line P side mid value i := by linarith
  refine ⟨fun fee paid => ?_, fun low => ?_⟩
  · rw [(two_lines tape constant i open_side filled_set move_int some_fills no_view average fee 0).1]
    linarith
  · rw [(two_lines tape constant i open_side filled_set move_int some_fills no_view average makerFee takerFee).2.1, makerFee, takerFee]
    linarith

-- measured: contracts[Contract = BTCUSDT][End of the queue]
/-- Result per fill of our orders at the end of the queue, 10 s later, before fees. `btcSpread` is the quoted spread, weighted by value. -/
noncomputable def btcFill : ℝ := -1.03692
-- measured: contracts[Contract = BTCUSDT][Spread, bp]
noncomputable def btcSpread : ℝ := 0.055816
-- measured: contracts[Contract = ETHUSDT][End of the queue]
noncomputable def ethFill : ℝ := -1.08568
-- measured: contracts[Contract = ETHUSDT][Spread, bp]
noncomputable def ethSpread : ℝ := 0.0827769
-- measured: contracts[Contract = XRPUSDT][End of the queue]
noncomputable def xrpFill : ℝ := -1.23359
-- measured: contracts[Contract = XRPUSDT][Spread, bp]
noncomputable def xrpSpread : ℝ := 1.17283
-- measured: contracts[Contract = DOGEUSDT][End of the queue]
noncomputable def dogeFill : ℝ := -1.33762
-- measured: contracts[Contract = DOGEUSDT][Spread, bp]
noncomputable def dogeSpread : ℝ := 1.02667
-- measured: contracts[Contract = LTCUSDT][End of the queue]
noncomputable def ltcFill : ℝ := -1.4168
-- measured: contracts[Contract = LTCUSDT][Spread, bp]
noncomputable def ltcSpread : ℝ := 1.53047
-- measured: contracts[Contract = ETCUSDT][End of the queue]
noncomputable def etcFill : ℝ := -1.69683
-- measured: contracts[Contract = ETCUSDT][Spread, bp]
noncomputable def etcSpread : ℝ := 1.46809
-- measured: contracts[Contract = ROSEUSDT][End of the queue]
noncomputable def roseFill : ℝ := -2.96969
-- measured: contracts[Contract = ROSEUSDT][Spread, bp]
noncomputable def roseSpread : ℝ := 5.20802
-- measured: contracts[Contract = ENJUSDT][End of the queue]
noncomputable def enjFill : ℝ := -3.3122
-- measured: contracts[Contract = ENJUSDT][Spread, bp]
noncomputable def enjSpread : ℝ := 7.10151

/-- Result of a fill and spread, contract by contract; ENJ stands apart. -/
noncomputable def seven : List (ℝ × ℝ) := [(btcFill, btcSpread), (ethFill, ethSpread), (xrpFill, xrpSpread), (dogeFill, dogeSpread),
  (ltcFill, ltcSpread), (etcFill, etcSpread), (roseFill, roseSpread)]

/-- **The fees keep them waiting, in every contract.** Take anybody who must trade, has no view, and loses per filled order what our simulated orders
lost in one of the eight contracts.

1. At the fees of a regular client waiting is cheaper than a market order, even if the market order cost nothing but its fee.
2. If both paid the same fee, a small order, which pays half a spread, would be better off as a market order in seven of the eight contracts; only in
   ENJ is half a spread more than a filled order loses. This takes the losses as we measured them; with other fees they might change.

An order that eats through several prices pays more than half a spread, so for large orders waiting may stay cheaper without the difference of fees. -/
theorem fees_keep_them_waiting [IsProbabilityMeasure Q] {filled : Set Ω} {move : Ω → ℝ} (filled_set : MeasurableSet filled)
    (move_int : Integrable move Q) (some_fills : 0 < Q.real filled) (no_view : ∫ ω, move ω ∂Q = 0) (half : ℝ) :
    (∀ c ∈ (enjFill, enjSpread) :: seven, half - against Q filled move = c.1 → ∀ take : ℝ, 0 ≤ take →
        ∫ ω, waiting filled move half take makerFee takerFee ω ∂Q < take + takerFee)
      ∧ (∀ c ∈ seven, half - against Q filled move = c.1 → ∀ fee : ℝ, c.2 / 2 + fee < ∫ ω, waiting filled move half (c.2 / 2) fee fee ω ∂Q)
      ∧ (half - against Q filled move = enjFill → ∀ fee : ℝ,
        ∫ ω, waiting filled move half (enjSpread / 2) fee fee ω ∂Q < enjSpread / 2 + fee) := by
  refine ⟨fun c hc lost take some => ?_, fun c hc lost fee => ?_, fun lost fee => ?_⟩
  · have small : -3.5 < c.1 := by
      simp only [seven, List.mem_cons, List.not_mem_nil, or_false] at hc
      rcases hc with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
        norm_num [btcFill, ethFill, xrpFill, dogeFill, ltcFill, etcFill, roseFill, enjFill]
    rw [(who_must_trade_waits_iff filled_set move_int some_fills half take makerFee takerFee).2 no_view, makerFee, takerFee]
    linarith
  · have large : c.2 / 2 < -c.1 := by
      simp only [seven, List.mem_cons, List.not_mem_nil, or_false] at hc
      rcases hc with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;>
        norm_num [btcFill, ethFill, xrpFill, dogeFill, ltcFill, etcFill, roseFill, btcSpread, ethSpread, xrpSpread, dogeSpread, ltcSpread, etcSpread,
          roseSpread]
    rw [(who_must_trade_waits_iff filled_set move_int some_fills half (c.2 / 2) fee fee).1, no_view]
    nlinarith [mul_pos some_fills (sub_pos.2 large)]
  · have wide : -enjFill < enjSpread / 2 := by norm_num [enjFill, enjSpread]
    rw [(who_must_trade_waits_iff filled_set move_int some_fills half (enjSpread / 2) fee fee).2 no_view]
    linarith

/-! ### The assumptions can hold together -/

/-- The buyer's side: the price goes up or down by one, each half of the time, and the order is filled only when it falls. The buyer
has no view, and after every fill the price stands one unit against them. -/
example : let Q : Measure ℝ := (1 / 2 : ENNReal) • Measure.dirac (-1) + (1 / 2 : ENNReal) • Measure.dirac 1
    Q Set.univ = 1 ∧ ∫ x, x ∂Q = 0 ∧ Q.real (Set.Iio 0) = 1 / 2 ∧ against Q (Set.Iio 0) (fun x => x) = 1 := by
  intro Q
  have finite (a : ℝ) : Integrable (fun x : ℝ => x) ((1 / 2 : ENNReal) • Measure.dirac a) :=
    (integrable_dirac (by simp)).smul_measure (by simp)
  have weight : Q.real (Set.Iio 0) = 1 / 2 := by simp [Q, measureReal_def]
  have fallen : Q.restrict (Set.Iio 0) = (1 / 2 : ENNReal) • Measure.dirac (-1) := by
    simp [Q, Measure.restrict_add, Measure.restrict_smul, restrict_dirac' (measurableSet_Iio (a := (0 : ℝ))), not_lt.2 (zero_le_one (α := ℝ))]
  refine ⟨?_, ?_, weight, ?_⟩
  · simp [Q, ENNReal.inv_two_add_inv_two]
  · rw [integral_add_measure (finite _) (finite _)]
    simp
  · rw [against, weight, fallen]
    simp

/-- The market's side, for every spread, wide or narrow: two coins decide the sides of two trades, and the first moves the mid-price by one. Then
`R₁ = 1` and `C₁ = 0`, the line is 2, and `average` holds with the buyer above. -/
example {s : ℝ} (positive : 0 < s) : ∃ (P : Measure (Bool × Bool)) (_ : IsProbabilityMeasure P) (price side mid value : ℕ → Bool × Bool → ℝ),
    Tape P price side mid value (fun _ _ => s) ∧ impact P side mid value 0 1 = 1 ∧ sameSide P side value 0 1 = 0
      ∧ line P side mid value 0 = 2 := by
  let P : Measure (Bool × Bool) := (4 : ENNReal)⁻¹ • Measure.count
  let coin : Bool → ℝ := fun b => if b then 1 else -1
  have mean (f : Bool × Bool → ℝ) : ∫ ω, f ω ∂P = (f (true, true) + f (true, false) + f (false, true) + f (false, false)) / 4 := by
    simp [P, integral_smul_measure, integral_count, Fintype.sum_prod_type]
    ring
  have : IsProbabilityMeasure P := ⟨by simp [P, ENNReal.inv_mul_cancel]⟩
  let side : ℕ → Bool × Bool → ℝ := fun i ω => if i = 0 then coin ω.1 else coin ω.2
  let mid : ℕ → Bool × Bool → ℝ := fun i ω => if i = 0 then 0 else coin ω.1
  have moved : impact P side mid (fun _ _ => 1) 0 1 = 1 := by rw [impact, mean, mean]; norm_num [mid, side, coin]
  have apart : sameSide P side (fun _ _ => 1) 0 1 = 0 := by rw [sameSide, mean, mean]; norm_num [side, coin]
  refine ⟨P, inferInstance, fun i ω => mid i ω + side i ω * (s / 2), side, mid, fun _ _ => 1,
    ⟨fun i ω => ?_, fun i => measurable_of_countable _, fun _ => measurable_const, fun _ => ⟨1, by simp⟩, by simp, fun i => .of_finite,
      fun i => .of_finite, by simp [positive], fun i ω => rfl⟩, moved, apart, by rw [line, moved, apart]; norm_num⟩
  rcases ω with ⟨a, b⟩
  cases a <;> cases b <;> by_cases h : i = 0 <;> simp [side, coin, h]

end SpreadImpactOutcome
