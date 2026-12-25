module

public import Common

/-!
# DeLise (2024) on crypto futures: how good would a forecast have to be?

Most fills of a waiting order come at the moment when the price turns against it. The paper leaves one way out open (p. 26): traders with a forecast
could withdraw their orders in time. The first theorem says when that pays, for any forecast and any distribution of the gains. The second says how
much of the loss the forecast must avoid at least, from three averages that can be measured. The third applies this to the first and the last place in
the queue. Amounts are in price steps, before fees.
-/

@[expose] public section

open MeasureTheory Set

namespace NegativeDriftOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω} {gain : Ω → ℝ} {bad stays : Set Ω}

/-- **When a forecast saves the maker.** `P` picks one of the fills that the maker would have without a forecast, and `gain` is what it brings: the
half-spread, less the move against the order, and less the fee if one wants to include it. `bad` are the fills that come together with an adverse
move, `stays` the fills that are left when the forecast has withdrawn the other orders in time. The maker earns exactly when the bad fills that are
left lose less than the others that are left bring. Nothing is assumed about the forecast. -/
theorem forecast_pays_iff (gain_int : Integrable gain P) (bad_set : MeasurableSet bad) :
    0 < ∫ ω in stays, gain ω ∂P ↔ -∫ ω in stays ∩ bad, gain ω ∂P < ∫ ω in stays \ bad, gain ω ∂P := by
  rw [← integral_inter_add_sdiff bad_set gain_int.integrableOn]
  constructor <;> intro h <;> linarith

/-- The part of the losses in bad fills that the forecast avoids. -/
noncomputable def avoided (P : Measure Ω) (gain : Ω → ℝ) (bad stays : Set Ω) : ℝ :=
  1 - (∫ ω in stays ∩ bad, gain ω ∂P) / ∫ ω in bad, gain ω ∂P

/-- **What a forecast must avoid.** Without a forecast the maker loses `loss` per fill. Two things are assumed about the fills without an adverse
move: all together they do not lose, and those that the forecast leaves bring in all at most `most` times the number of such fills. Then a maker who
earns with the forecast avoids more than the share `1 - (share of the other fills) * most / loss` of the losses in bad fills. The more of the fills
are bad, and the more the maker loses without a forecast, the better the forecast must be. A fee may be part of `gain`; it raises the loss and lowers
`most`. -/
theorem what_a_forecast_must_avoid [IsProbabilityMeasure P] (gain_int : Integrable gain P) (bad_set : MeasurableSet bad)
    {loss most : ℝ} (loses : 0 < loss) (some : 0 ≤ most) (without : ∫ ω, gain ω ∂P = -loss) (others : 0 ≤ ∫ ω in badᶜ, gain ω ∂P)
    (cap : ∫ ω in stays \ bad, gain ω ∂P ≤ (1 - P.real bad) * most) (earns : 0 < ∫ ω in stays, gain ω ∂P) :
    1 - (1 - P.real bad) * most / loss < avoided P gain bad stays := by
  have kept := (forecast_pays_iff gain_int bad_set).1 earns
  have total := integral_add_compl bad_set gain_int
  rw [without] at total
  unfold avoided
  set all := ∫ ω in bad, gain ω ∂P
  set left := ∫ ω in stays ∩ bad, gain ω ∂P
  have limit : -left < (1 - P.real bad) * most := kept.trans_le cap
  have size : P.real bad ≤ 1 := measureReal_le_one
  have room : 0 ≤ (1 - P.real bad) * most := mul_nonneg (by linarith) some
  have part : left / all < (1 - P.real bad) * most / loss := by
    rw [← neg_div_neg_eq, div_lt_div_iff₀ (by linarith) loses]
    calc -left * loss < (1 - P.real bad) * most * loss := mul_lt_mul_of_pos_right limit loses
      _ ≤ (1 - P.real bad) * most * -all := mul_le_mul_of_nonneg_left (by linarith) room
  linarith

-- measured: after_fill[Filled = front][Half-spread]
/-- The first in the queue: distance from the price of the order to the mid-price of the last book before the fill, averaged over the fills. -/
noncomputable def firstHalf : ℝ := 0.458997
-- measured: after_fill[Filled = front][After 1 s]
/-- How far the mid-price has moved against the order one second after that book. -/
noncomputable def firstMove : ℝ := 1.14474
-- measured: after_fill[Filled = front][Filled in the 0.1 s of an adverse move %]
noncomputable def firstBad : ℝ := 69.9946
-- measured: after_fill[Filled = back][Half-spread]
/-- The same for the last in the queue. -/
noncomputable def lastHalf : ℝ := 0.383821
-- measured: after_fill[Filled = back][After 1 s]
noncomputable def lastMove : ℝ := 1.45894
-- measured: after_fill[Filled = back][Filled in the 0.1 s of an adverse move %]
noncomputable def lastBad : ℝ := 92.4441

/-- **The two ends of the queue.** Take any market in which the fills have the three averages that we measured, one second after the fill and before
fees. Let the fills without an adverse move not lose in all, and let those that the forecast leaves bring no more than one whole price step for each
of them, twice what a spread of one step gives. Then a forecast that makes the maker earn avoids more than 56% of the losses in bad fills if this
maker is always first in the queue, and more than 92% if always last. -/
theorem how_good_the_forecast_must_be [IsProbabilityMeasure P] (gain_int : Integrable gain P) (bad_set : MeasurableSet bad)
    (others : 0 ≤ ∫ ω in badᶜ, gain ω ∂P) (cap : ∫ ω in stays \ bad, gain ω ∂P ≤ (1 - P.real bad) * 1) (earns : 0 < ∫ ω in stays, gain ω ∂P) :
    (P.real bad = firstBad / 100 → ∫ ω, gain ω ∂P = firstHalf - firstMove → 0.56 < avoided P gain bad stays)
      ∧ (P.real bad = lastBad / 100 → ∫ ω, gain ω ∂P = lastHalf - lastMove → 0.92 < avoided P gain bad stays) := by
  refine ⟨fun share average => ?_, fun share average => ?_⟩
  · have bound := what_a_forecast_must_avoid gain_int bad_set (loss := firstMove - firstHalf) (by norm_num [firstMove, firstHalf]) zero_le_one
      (by rw [average]; ring) others cap earns
    rw [share] at bound
    refine lt_trans ?_ bound
    norm_num [firstBad, firstMove, firstHalf]
  · have bound := what_a_forecast_must_avoid gain_int bad_set (loss := lastMove - lastHalf) (by norm_num [lastMove, lastHalf]) zero_le_one
      (by rw [average]; ring) others cap earns
    rw [share] at bound
    refine lt_trans ?_ bound
    norm_num [lastBad, lastMove, lastHalf]

/-- The assumptions can hold together, with either pair of averages. There are two kinds of fills, the bad ones with the measured share; the others bring half a
price step each, and a perfect forecast leaves only them. -/
example {share average : ℝ} (measured : share = firstBad / 100 ∧ average = firstHalf - firstMove ∨ share = lastBad / 100 ∧ average = lastHalf - lastMove) :
    ∃ (P : Measure Bool) (gain : Bool → ℝ) (bad stays : Set Bool), IsProbabilityMeasure P ∧ Integrable gain P ∧ MeasurableSet bad ∧ P.real bad = share
      ∧ ∫ ω, gain ω ∂P = average ∧ 0 ≤ ∫ ω in badᶜ, gain ω ∂P ∧ ∫ ω in stays \ bad, gain ω ∂P ≤ (1 - P.real bad) * 1 ∧ 0 < ∫ ω in stays, gain ω ∂P := by
  have low : 0 < share := by rcases measured with ⟨h, _⟩ | ⟨h, _⟩ <;> rw [h] <;> norm_num [firstBad, lastBad]
  have high : share < 1 := by rcases measured with ⟨h, _⟩ | ⟨h, _⟩ <;> rw [h] <;> norm_num [firstBad, lastBad]
  let P : Measure Bool := ENNReal.ofReal share • Measure.dirac true + ENNReal.ofReal (1 - share) • Measure.dirac false
  let gain : Bool → ℝ := fun b => if b then (average - (1 - share) / 2) / share else 1 / 2
  have prob : IsProbabilityMeasure P := ⟨by
    simp only [P, add_apply, smul_apply, measure_univ, smul_eq_mul, mul_one]
    rw [← ENNReal.ofReal_add low.le (by linarith)]
    simp⟩
  have some : P.real {true} = share := by simp [P, measureReal_def, low.le]
  have rest : P.real {false} = 1 - share := by simp [P, measureReal_def, high.le]
  have flip : ({true} : Set Bool)ᶜ = {false} := by ext b; cases b <;> simp
  have same : ({false} : Set Bool) \ {true} = {false} := by ext b; cases b <;> simp
  have one : ∀ b, ∫ ω in {b}, gain ω ∂P = P.real {b} * gain b := fun b => by rw [integral_singleton, smul_eq_mul]
  refine ⟨P, gain, {true}, {false}, prob, Integrable.of_finite, measurableSet_singleton _, some, ?_, ?_, ?_, ?_⟩
  · rw [← integral_add_compl (measurableSet_singleton true) Integrable.of_finite, flip, one, one, some, rest]
    simp only [gain]
    simp only [ite_true, Bool.false_eq_true, ite_false]
    field_simp
    ring
  · rw [flip, one, rest]; simp only [gain]; norm_num; linarith
  · rw [same, one, rest, some]; simp only [gain]; norm_num; linarith
  · rw [one, rest]; simp only [gain]; norm_num; linarith

end NegativeDriftOutcome
