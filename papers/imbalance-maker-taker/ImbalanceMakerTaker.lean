module

public import Common
public import Mathlib.MeasureTheory.Integral.Bochner.Set

/-!
# Albers, Cucuringu, Howison and Shestopaloff (2025): the dilemma of a waiting order

An order waits at the best price until the price moves. If the price moves against it, the order was filled; if the price runs away in its favour, it
was not (section 6, facts 1 and 2). So the order collects every bad move and no good one. A signal that finds good moves, such as the imbalance of the
queues, does not help it; the taker who catches these moves pays half of the spread and the fee instead.
-/

@[expose] public section

open MeasureTheory Set

namespace ImbalanceMakerTaker

variable {Ω : Type*} [MeasurableSpace Ω] {P : Measure Ω}

/-- An order at the best price of its own side. `move` is the next change of the mid-price, positive when it favours the order.
Nothing is assumed about the case in which the price does not move: there some orders are filled and others are not. -/
structure Order (P : Measure Ω) where
  move : Ω → ℝ
  filled : Set Ω
  move_integrable : Integrable move P
  filled_measurable : MeasurableSet filled
  /-- The price passes the order only after the order has traded. -/
  against : ∀ ω, move ω < 0 → ω ∈ filled
  /-- When the price runs away in favour of the order, the order is left behind. -/
  missed : ∀ ω, 0 < move ω → ω ∉ filled

/-- The assumptions can be met: every price move belongs to such an order, here one that is filled whenever the price does not rise. -/
def Order.ofMove (move : Ω → ℝ) (measurable : Measurable move) (integrable : Integrable move P) : Order P where
  move := move
  filled := {ω | move ω ≤ 0}
  move_integrable := integrable
  filled_measurable := measurableSet_le measurable measurable_const
  against := fun _ h => h.le
  missed := fun _ h => not_le.2 h

namespace Order

variable (O : Order P)

/-- Average size of the moves in favour of the order, and of those against it; a move of the other kind counts as zero. -/
noncomputable def goodMoves : ℝ := ∫ ω, max (O.move ω) 0 ∂P
noncomputable def badMoves : ℝ := ∫ ω, max (-O.move ω) 0 ∂P

/-- What the maker earns with an order that they sent: half of the spread, the rebate and the move if it is filled, else nothing. -/
noncomputable def maker (half rebate : ℝ) (ω : Ω) : ℝ := O.filled.indicator (fun ω => half + rebate + O.move ω) ω

/-- What a taker earns who trades in the same direction at once: always the move, minus half of the spread and the fee. -/
def taker (half fee : ℝ) (ω : Ω) : ℝ := O.move ω - half - fee

/-- On a filled order the move is never good. -/
theorem move_when_filled (ω : Ω) : O.filled.indicator O.move ω = -max (-O.move ω) 0 := by
  by_cases h : ω ∈ O.filled
  · have : O.move ω ≤ 0 := not_lt.1 fun good => O.missed ω good h
    rw [indicator_of_mem h, max_eq_left (by linarith), neg_neg]
  · have : 0 ≤ O.move ω := not_lt.1 fun bad => h (O.against ω bad)
    rw [indicator_of_notMem h, max_eq_right (by linarith), neg_zero]

theorem sum_when_filled : ∫ ω in O.filled, O.move ω ∂P = -O.badMoves := by
  rw [← integral_indicator O.filled_measurable, badMoves, ← integral_neg]
  exact integral_congr_ae (Filter.Eventually.of_forall O.move_when_filled)

theorem sum_when_missed : ∫ ω in O.filledᶜ, O.move ω ∂P = O.goodMoves := by
  have split := integral_add_compl O.filled_measurable O.move_integrable
  have parts : ∫ ω, O.move ω ∂P = O.goodMoves - O.badMoves := by
    rw [goodMoves, badMoves, ← integral_sub O.move_integrable.pos_part O.move_integrable.neg_part]
    refine integral_congr_ae (Filter.Eventually.of_forall fun ω => ?_)
    rcases le_total (O.move ω) 0 with h | h
    · simp [max_eq_right h, max_eq_left (neg_nonneg.2 h)]
    · simp [max_eq_left h, max_eq_right (neg_nonpos.2 h)]
  rw [O.sum_when_filled] at split
  linarith

variable [IsProbabilityMeasure P]

/-- **The maker gets only the bad moves, the taker gets all.** The expected profit of an order that was sent is the sum of half-spread and rebate,
times the chance of a fill, minus the bad moves. The good moves do not appear: a signal that finds more of them is worth nothing to the maker. They do
appear for the taker, who pays half of the spread and the fee every time. -/
theorem who_gets_the_moves (half rebate fee : ℝ) :
    ∫ ω, O.maker half rebate ω ∂P = (half + rebate) * P.real O.filled - O.badMoves
      ∧ ∫ ω, O.taker half fee ω ∂P = O.goodMoves - O.badMoves - half - fee := by
  constructor
  · have paid : IntegrableOn (fun _ : Ω => half + rebate) O.filled P := integrableOn_const
    simp only [maker]
    rw [integral_indicator O.filled_measurable, integral_add paid O.move_integrable.integrableOn, O.sum_when_filled, setIntegral_const,
      smul_eq_mul]
    ring
  · have all := integral_add_compl O.filled_measurable O.move_integrable
    rw [O.sum_when_filled, O.sum_when_missed] at all
    simp only [taker, sub_sub]
    rw [integral_sub O.move_integrable (integrable_const _)]
    simp only [integral_const, probReal_univ, one_smul]
    linarith

/-- **The dilemma.** If the price can move against the order at all, the average move after a fill is a loss, while the average move of
the orders that were not filled is no loss. Both are averages over many orders: a single fill can turn out well later. -/
theorem fills_are_bad_news (can_fall : 0 < P {ω | O.move ω < 0}) :
    (∫ ω in O.filled, O.move ω ∂P) / P.real O.filled < 0 ∧ 0 ≤ (∫ ω in O.filledᶜ, O.move ω ∂P) / P.real O.filledᶜ := by
  have inside : {ω | O.move ω < 0} ⊆ O.filled := fun ω h => O.against ω h
  have some_fills : 0 < P.real O.filled := by
    rw [measureReal_def]
    exact ENNReal.toReal_pos (can_fall.trans_le (measure_mono inside)).ne' (measure_ne_top _ _)
  have bad : 0 < O.badMoves := by
    refine (integral_pos_iff_support_of_nonneg (fun ω => le_max_right _ _) O.move_integrable.neg_part).2 ?_
    refine can_fall.trans_le (measure_mono fun ω h => ?_)
    have : (0 : ℝ) < max (-O.move ω) 0 := lt_max_of_lt_left (neg_pos.2 h)
    exact this.ne'
  constructor
  · rw [O.sum_when_filled]
    exact div_neg_of_neg_of_pos (neg_neg_of_pos bad) some_fills
  · rw [O.sum_when_missed]
    exact div_nonneg (integral_nonneg fun ω => le_max_right _ _) measureReal_nonneg

end Order

/-! ## The condition for gain and loss -/

variable [IsProbabilityMeasure P]

/-- **When both sides of a trade lose.** `drift` is the move of the mid-price after a trade in the direction of the taker, up to the moment at which
both are valued. The maker gains when it is smaller than the half-spread plus the rebate, the taker when it is larger than the half-spread plus the
fee. Together they lose what the exchange keeps, and if the average drift lies in the gap between the two, both lose. -/
theorem both_lose_iff (drift : Ω → ℝ) (integrable : Integrable drift P) (half rebate fee : ℝ) :
    (∫ ω, (half + rebate - drift ω) ∂P) + ∫ ω, (drift ω - half - fee) ∂P = -(fee - rebate)
      ∧ ((∫ ω, (half + rebate - drift ω) ∂P < 0 ∧ ∫ ω, (drift ω - half - fee) ∂P < 0)
        ↔ half + rebate < ∫ ω, drift ω ∂P ∧ ∫ ω, drift ω ∂P < half + fee) := by
  have a : ∫ ω, (half + rebate - drift ω) ∂P = half + rebate - ∫ ω, drift ω ∂P := by
    rw [integral_sub (integrable_const _) integrable]; simp
  have b : ∫ ω, (drift ω - half - fee) ∂P = ∫ ω, drift ω ∂P - half - fee := by
    simp only [sub_sub]
    rw [integral_sub integrable (integrable_const _)]; simp
  rw [a, b]
  refine ⟨by ring, ⟨fun h => ⟨by linarith [h.1], by linarith [h.2]⟩, fun h => ⟨by linarith [h.1], by linarith [h.2]⟩⟩⟩

end ImbalanceMakerTaker
