module

public import Common

/-!
# Cartea, Donnelly and Jaimungal (2018) on real queues: how early in the queue must an order be?

The imbalance tells a maker where the price will go. Whether that is worth money depends on the place in the queue. The orders in front must be gone
before the maker's order is filled, so whoever stands further back is filled only when more of the queue goes, and that is when the price moves most
against the order. The first theorem derives this from one assumption. The second says that there is one last place that pays, and that a wider
spread, a lower fee or a rebate moves it back. The third puts the measured averages on the two sides of it. All amounts are in basis points of the
price.
-/

@[expose] public section

open MeasureTheory Set

namespace ImbalanceMarketMakingOutcome

variable {μ : Measure ℝ} {move : ℝ → ℝ}

/-- Average move of the price against an order that has the size `x` in front of it in the queue. `μ` is the distribution of the size that goes from
the queue while the order waits, and `move v` the average move against the order after the size `v` has gone. The order is filled when more than `x`
goes, so the average is over these cases alone. The first in the queue has `x = 0`. -/
noncomputable def against (μ : Measure ℝ) (move : ℝ → ℝ) (x : ℝ) : ℝ := (∫ v in Ioi x, move v ∂μ) / μ.real (Ioi x)

/-- **Whoever stands further back meets larger moves.** The only assumption about the market is that the price moves at least as far against the order
when more of the queue goes. -/
theorem further_back_meets_larger_moves [IsProbabilityMeasure μ] (more : Monotone move) (average : Integrable move μ) {x y : ℝ}
    (behind : x ≤ y) (filled : 0 < μ.real (Ioi y)) : against μ move x ≤ against μ move y := by
  have cut : Ioi x = Ioc x y ∪ Ioi y := (Ioc_union_Ioi_eq_Ioi behind).symm
  have apart : Disjoint (Ioc x y) (Ioi y) := Set.disjoint_left.2 fun v a b => not_lt.2 a.2 b
  have sum : ∫ v in Ioi x, move v ∂μ = (∫ v in Ioc x y, move v ∂μ) + ∫ v in Ioi y, move v ∂μ := by
    rw [cut, setIntegral_union apart measurableSet_Ioi average.integrableOn average.integrableOn]
  have size : μ.real (Ioi x) = μ.real (Ioc x y) + μ.real (Ioi y) := by
    rw [cut, measureReal_union apart measurableSet_Ioi]
  have low : ∫ v in Ioc x y, move v ∂μ ≤ move y * μ.real (Ioc x y) := by
    have := setIntegral_mono_on (μ := μ) (s := Ioc x y) average.integrableOn (integrable_const (move y)).integrableOn measurableSet_Ioc
      fun v hv => more hv.2
    simpa [mul_comm] using this
  have high : move y * μ.real (Ioi y) ≤ ∫ v in Ioi y, move v ∂μ := by
    have := setIntegral_mono_on (μ := μ) (s := Ioi y) (integrable_const (move y)).integrableOn average.integrableOn measurableSet_Ioi
      fun v hv => more (le_of_lt hv)
    simpa [mul_comm] using this
  have some : 0 ≤ μ.real (Ioc x y) := measureReal_nonneg
  unfold against
  rw [sum, size, div_le_div_iff₀ (by linarith) filled]
  nlinarith [mul_le_mul_of_nonneg_right low filled.le, mul_le_mul_of_nonneg_left high some]

/-- The last place that pays, in a queue of the size `length`: `keeps` is what a fill brings before the price moves, which is the half-spread less the fee and the
cost of closing, plus a rebate. If no place pays, it is zero, the very front. -/
noncomputable def lastPlace (μ : Measure ℝ) (move : ℝ → ℝ) (length keeps : ℝ) : ℝ := sSup {x | x ∈ Icc 0 length ∧ 0 < keeps - against μ move x}

/-- **One place decides.** Every place before `lastPlace` earns money on average, no place behind it does, and a maker who keeps more per fill
can stand at least as far back. -/
theorem one_place_decides [IsProbabilityMeasure μ] (more : Monotone move) (average : Integrable move μ) {length : ℝ}
    (filled : 0 < μ.real (Ioi length)) (keeps : ℝ) :
    (∀ x ∈ Icc 0 length, x < lastPlace μ move length keeps → 0 < keeps - against μ move x)
      ∧ (∀ x ∈ Icc 0 length, lastPlace μ move length keeps < x → keeps - against μ move x ≤ 0)
      ∧ ∀ further ≥ keeps, lastPlace μ move length keeps ≤ lastPlace μ move length further := by
  have bound : ∀ k, BddAbove {x | x ∈ Icc 0 length ∧ 0 < k - against μ move x} := fun k => ⟨length, fun x hx => hx.1.2⟩
  have nonneg : ∀ k, 0 ≤ lastPlace μ move length k := fun k => Real.sSup_nonneg fun x hx => hx.1.1
  refine ⟨fun x inside before => ?_, fun x inside after => ?_, fun further larger => ?_⟩
  · have there : {x | x ∈ Icc 0 length ∧ 0 < keeps - against μ move x}.Nonempty := by
      by_contra none
      rw [Set.not_nonempty_iff_eq_empty] at none
      rw [lastPlace, none, Real.sSup_empty] at before
      exact absurd inside.1 (not_le.2 before)
    obtain ⟨y, ⟨inY, pays⟩, behind⟩ := exists_lt_of_lt_csSup there before
    have := further_back_meets_larger_moves more average behind.le
      (filled.trans_le (measureReal_mono (Ioi_subset_Ioi inY.2)))
    linarith
  · by_contra pays
    exact absurd (le_csSup (bound keeps) ⟨inside, not_le.1 pays⟩) (not_le.2 after)
  · rcases {x | x ∈ Icc 0 length ∧ 0 < keeps - against μ move x}.eq_empty_or_nonempty with none | there
    · calc lastPlace μ move length keeps = 0 := by rw [lastPlace, none, Real.sSup_empty]
        _ ≤ _ := nonneg further
    · exact csSup_le_csSup (bound further) there fun x hx => ⟨hx.1, by linarith [hx.2]⟩

-- measured: fills[Filled = first in the queue][Half-spread]
/-- Half-spread per fill of the first in the queue, the widest of the three places. -/
noncomputable def half : ℝ := 1.80303
-- measured: fills[Filled = first in the queue][Price moves against it]
noncomputable def firstMove : ℝ := 1.42541
-- measured: fills[Filled = middle of the queue][Price moves against it]
noncomputable def middleMove : ℝ := 3.18562
-- measured: fills[Filled = end of the queue][Price moves against it]
noncomputable def endMove : ℝ := 3.3129
-- measured: fills[Filled = first in the queue][Before fees]
noncomputable def firstBefore : ℝ := 0.377627
-- measured: fills[Filled = first in the queue][After the best fees]
noncomputable def firstBest : ℝ := 0.0953077
-- measured: fills[Filled = first in the queue][After regular fees]
noncomputable def firstRegular : ℝ := -1.97693
/-- The highest rebate per fill that we know of at this exchange, for its largest market makers in its least traded contracts from August 2025. It is
not a measurement: the source is in the report of `papers/realized-spread-term`. -/
noncomputable def topRebate : ℝ := 1.25

/-- **The queue decided.** If a market with the assumption above has the averages that we measured for the first and the middle place, then
(1) with the best public fee the first place pays, and no place from the middle on does;
(2) with the fee of a regular client no place pays, not even the first;
(3) from the middle on no place pays with the highest rebate either, even if closing cost nothing. -/
theorem the_queue_decided [IsProbabilityMeasure μ] (more : Monotone move) (average : Integrable move μ) {middle length : ℝ}
    (filled : 0 < μ.real (Ioi length)) (first : against μ move 0 = firstMove)
    (there : against μ move middle = middleMove) :
    (0 < half - (firstBefore - firstBest) - against μ move 0 ∧ ∀ x ∈ Icc middle length, half - (firstBefore - firstBest) - against μ move x < 0)
      ∧ (∀ x ∈ Icc 0 length, half - (firstBefore - firstRegular) - against μ move x < 0)
      ∧ ∀ x ∈ Icc middle length, half + topRebate - against μ move x < 0 := by
  have back : ∀ x y, x ≤ y → y ≤ length → against μ move x ≤ against μ move y := fun x y behind inY =>
    further_back_meets_larger_moves more average behind (filled.trans_le (measureReal_mono (Ioi_subset_Ioi inY)))
  refine ⟨⟨?_, fun x hx => ?_⟩, fun x hx => ?_, fun x hx => ?_⟩
  · rw [first]; norm_num [half, firstBefore, firstBest, firstMove]
  · have := back middle x hx.1 hx.2
    rw [there] at this
    have : half - (firstBefore - firstBest) < middleMove := by norm_num [half, firstBefore, firstBest, middleMove]
    linarith
  · have := back 0 x hx.1 hx.2
    rw [first] at this
    have : half - (firstBefore - firstRegular) < firstMove := by norm_num [half, firstBefore, firstRegular, firstMove]
    linarith
  · have := back middle x hx.1 hx.2
    rw [there] at this
    have : half + topRebate < middleMove := by norm_num [half, topRebate, middleMove]
    linarith

/-- The assumptions can hold together. Half of the time only the front of the queue goes (size 1) and the price moves a little in favour of the order,
half of the time the whole queue goes (size 3) and it moves far against it. Then the first place and one with the size 2 in front of it have the two
measured averages. -/
example : ∃ (μ : Measure ℝ) (move : ℝ → ℝ), IsProbabilityMeasure μ ∧ Monotone move ∧ Integrable move μ ∧ 0 < μ.real (Ioi 2)
    ∧ against μ move 0 = firstMove ∧ against μ move 2 = middleMove := by
  let μ : Measure ℝ := (2⁻¹ : ENNReal) • Measure.dirac 1 + (2⁻¹ : ENNReal) • Measure.dirac 3
  let move : ℝ → ℝ := fun v => if v ≤ 2 then 2 * firstMove - middleMove else middleMove
  have prob : IsProbabilityMeasure μ := ⟨by simp [μ, ENNReal.inv_two_add_inv_two]⟩
  have low : 2 * firstMove - middleMove ≤ middleMove := by norm_num [firstMove, middleMove]
  have more : Monotone move := fun a b h => by
    simp only [move]
    split_ifs <;> linarith
  have all : ∀ f : ℝ → ℝ, Integrable f μ := fun f =>
    ((integrable_dirac (by simp)).smul_measure (by simp)).add_measure ((integrable_dirac (by simp)).smul_measure (by simp))
  have whole : ∀ f : ℝ → ℝ, ∫ v, f v ∂μ = (f 1 + f 3) / 2 := fun f => by
    simp only [μ]
    rw [integral_add_measure ((integrable_dirac (by simp)).smul_measure (by simp)) ((integrable_dirac (by simp)).smul_measure (by simp)),
      integral_smul_measure, integral_smul_measure, integral_dirac, integral_dirac]
    simp
    ring
  have part : ∀ (f : ℝ → ℝ) (x : ℝ), ∫ v in Ioi x, f v ∂μ = ((Ioi x).indicator f 1 + (Ioi x).indicator f 3) / 2 := fun f x => by
    rw [← integral_indicator measurableSet_Ioi, whole]
  have size : ∀ x : ℝ, μ.real (Ioi x) = ((Ioi x).indicator (fun _ => (1 : ℝ)) 1 + (Ioi x).indicator (fun _ => (1 : ℝ)) 3) / 2 := fun x => by
    rw [← part, setIntegral_const, smul_eq_mul, mul_one]
  refine ⟨μ, move, prob, more, all move, ?_, ?_, ?_⟩
  · rw [size]; norm_num [indicator]
  · rw [against, size, part]; norm_num [indicator, move, firstMove, middleMove]
  · rw [against, size, part]; norm_num [indicator, move, firstMove, middleMove]

/-- The measured order of the three places is the one of the first theorem. -/
example : firstMove < middleMove ∧ middleMove < endMove := by norm_num [firstMove, middleMove, endMove]

end ImbalanceMarketMakingOutcome
