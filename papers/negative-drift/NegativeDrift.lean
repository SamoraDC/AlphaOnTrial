module

public import Common
public import Mathlib.MeasureTheory.Integral.Bochner.Set
public import Mathlib.MeasureTheory.Measure.Prod
public import Mathlib.Probability.ConditionalProbability

/-!
# DeLise (2024): a waiting order is filled just when the price turns against it

One step of time and one waiting order. A move is counted in the direction that is good for the order: up for a buy order. A move
against the order always fills it, any other move fills it with the same chance `rate`. The paper has moves of one price step
(section 3); here they may have any size, because in a market with a fine price step one move is many steps.
-/

@[expose] public section

open MeasureTheory ProbabilityTheory Set

namespace NegativeDrift

variable {Ω : Type*} [MeasurableSpace Ω]

/-- The market of section 3 around one waiting order, with moves of any size. -/
structure Market (P : Measure Ω) where
  /-- Move of the mid-price in this step; above zero is good for the order. -/
  move : Ω → ℝ
  /-- The event `f` of the paper: the order is filled in this step. -/
  fill : Set Ω
  /-- `R_f`: the chance of a fill when the price does not move against the order. -/
  rate : ℝ
  move_measurable : Measurable move
  move_integrable : Integrable move P
  fill_measurable : MeasurableSet fill
  rate_nonneg : 0 ≤ rate
  /-- `P(f | D) = 1`: a price that passes the order fills it. -/
  sure : ∀ᵐ ω ∂P, move ω < 0 → ω ∈ fill
  /-- `P(f | M) = P(f | U) = R_f`: otherwise the fill does not depend on the move. -/
  coin : ∀ B : Set ℝ, MeasurableSet B → B ⊆ Ici 0 → P (move ⁻¹' B ∩ fill) = ENNReal.ofReal rate * P (move ⁻¹' B)

namespace Market

variable {P : Measure Ω} (M : Market P)

/-- `P(D)`: the chance of a move against the order. -/
noncomputable def adverse : ℝ := P.real {ω | M.move ω < 0}

/-- What such moves cost on average, over all steps: their chance times their average size. In a market with moves of one
price step it is `P(D)` itself. -/
noncomputable def loss : ℝ := ∫ ω, max (-M.move ω) 0 ∂P

/-- The average move in the steps with a fill, `E[d | f]`. -/
noncomputable def drift : ℝ := ∫ ω, M.move ω ∂P[|M.fill]

/-- Profit per fill: the half-spread, plus the move at the fill, minus the fee. All in one unit, for example price steps. -/
noncomputable def profit (half fee : ℝ) : ℝ := half + M.drift - fee

/-- Such a market exists for every law of the moves and every chance of a fill: flip a coin in addition to the move. -/
noncomputable def ofCoin (law : Measure ℝ) [IsProbabilityMeasure law] (integrable : Integrable (fun r => r) law) (rate : ℝ)
    (low : 0 ≤ rate) (high : rate ≤ 1) : Market (law.prod (volume.restrict (Icc (0 : ℝ) 1))) where
  move := Prod.fst
  fill := {x | x.1 < 0} ∪ {x | x.2 ∈ Icc 0 rate}
  rate := rate
  move_measurable := measurable_fst
  move_integrable := integrable.comp_fst _
  fill_measurable := (measurableSet_lt measurable_fst measurable_const).union (measurable_snd measurableSet_Icc)
  rate_nonneg := low
  sure := Filter.Eventually.of_forall fun _ h => Or.inl h
  coin B hB good := by
    have shape : Prod.fst ⁻¹' B ∩ ({x : ℝ × ℝ | x.1 < 0} ∪ {x | x.2 ∈ Icc 0 rate}) = B ×ˢ Icc 0 rate := by
      ext x
      simp only [mem_inter_iff, mem_preimage, mem_union, mem_ofPred_eq, mem_prod]
      constructor
      · rintro ⟨h, h' | h'⟩
        · exact absurd (good h) (not_le.2 h')
        · exact ⟨h, h'⟩
      · exact fun h => ⟨h.1, Or.inr h.2⟩
    have whole : (Prod.fst ⁻¹' B : Set (ℝ × ℝ)) = B ×ˢ univ := by ext x; simp
    have inside : Icc (0 : ℝ) rate ∩ Icc 0 1 = Icc 0 rate := inter_eq_left.2 (Icc_subset_Icc_right high)
    rw [shape, whole, Measure.prod_prod, Measure.prod_prod, Measure.restrict_apply measurableSet_Icc, inside]
    simp [mul_comm]

/-- The moves that do not hurt, in the steps with a fill, are a fair sample of all such moves. -/
theorem good_moves : ∫ ω in M.fill ∩ {ω | 0 ≤ M.move ω}, M.move ω ∂P = M.rate * ∫ ω in {ω | 0 ≤ M.move ω}, M.move ω ∂P := by
  have set_eq : {ω | 0 ≤ M.move ω} = M.move ⁻¹' Ici 0 := rfl
  have sets : MeasurableSet (M.move ⁻¹' Ici (0 : ℝ)) := M.move_measurable measurableSet_Ici
  have same : (P.restrict (M.fill ∩ M.move ⁻¹' Ici 0)).map M.move
      = ENNReal.ofReal M.rate • (P.restrict (M.move ⁻¹' Ici 0)).map M.move := by
    ext B hB
    have := M.coin (B ∩ Ici 0) (hB.inter measurableSet_Ici) inter_subset_right
    rw [smul_apply, Measure.map_apply M.move_measurable hB, Measure.map_apply M.move_measurable hB,
      Measure.restrict_apply (M.move_measurable hB), Measure.restrict_apply (M.move_measurable hB), smul_eq_mul, ← preimage_inter, ← this,
      preimage_inter]
    congr 1
    ext ω
    simp only [mem_inter_iff]
    tauto
  have left := integral_map (μ := P.restrict (M.fill ∩ M.move ⁻¹' Ici 0)) M.move_measurable.aemeasurable
    (f := fun r : ℝ => r) (by fun_prop)
  have right := integral_map (μ := P.restrict (M.move ⁻¹' Ici 0)) M.move_measurable.aemeasurable (f := fun r : ℝ => r) (by fun_prop)
  rw [set_eq, ← left, same, integral_smul_measure, right, ENNReal.toReal_ofReal M.rate_nonneg, smul_eq_mul]

theorem bad_measurable : MeasurableSet {ω | M.move ω < 0} := measurableSet_lt M.move_measurable measurable_const

/-- Up to steps of chance zero, a move against the order is a step with a fill. -/
theorem bad_filled : (M.fill ∩ {ω | M.move ω < 0} : Set Ω) =ᵐ[P] {ω | M.move ω < 0} := by
  refine Filter.eventuallyEqSet_iff.2 ?_
  filter_upwards [M.sure] with ω h
  exact ⟨fun x => x.2, fun x => ⟨h x, x⟩⟩

theorem split_fill : M.fill = (M.fill ∩ {ω | M.move ω < 0}) ∪ (M.fill ∩ {ω | 0 ≤ M.move ω}) := by
  ext ω
  simp only [mem_union, mem_inter_iff, mem_ofPred_eq]
  constructor
  · intro h
    rcases lt_or_ge (M.move ω) 0 with a | a
    · exact Or.inl ⟨h, a⟩
    · exact Or.inr ⟨h, a⟩
  · rintro (h | h) <;> exact h.1

theorem split_disjoint : Disjoint (M.fill ∩ {ω | M.move ω < 0}) (M.fill ∩ {ω | 0 ≤ M.move ω}) :=
  Set.disjoint_left.2 fun ω a b => by
    have low : M.move ω < 0 := a.2
    have high : 0 ≤ M.move ω := b.2
    linarith

theorem good_measurable : MeasurableSet {ω | 0 ≤ M.move ω} := measurableSet_le measurable_const M.move_measurable

/-- `loss` is what the moves against the order add up to. -/
theorem loss_eq : ∫ ω in {ω | M.move ω < 0}, M.move ω ∂P = -M.loss := by
  rw [loss, ← integral_neg, ← integral_indicator M.bad_measurable]
  refine integral_congr_ae (Filter.Eventually.of_forall fun ω => ?_)
  by_cases h : M.move ω < 0
  · simp [indicator, h, max_eq_left (by linarith : (0 : ℝ) ≤ -M.move ω)]
  · simp [indicator, h, max_eq_right (by linarith : -M.move ω ≤ 0)]

variable [IsProbabilityMeasure P]

/-- The last line of the paper's list: `P(f) = P(D) + R_f (1 - P(D))`. -/
theorem chance_of_fill : P.real M.fill = M.adverse + M.rate * (1 - M.adverse) := by
  have good : P.real (M.fill ∩ {ω | 0 ≤ M.move ω}) = M.rate * P.real {ω | 0 ≤ M.move ω} := by
    have := M.coin (Ici 0) measurableSet_Ici subset_rfl
    rw [inter_comm] at this
    simp only [measureReal_def]
    change (P (M.fill ∩ M.move ⁻¹' Ici 0)).toReal = _ * (P (M.move ⁻¹' Ici 0)).toReal
    rw [this, ENNReal.toReal_mul, ENNReal.toReal_ofReal M.rate_nonneg]
  have other : {ω | 0 ≤ M.move ω} = {ω | M.move ω < 0}ᶜ := by ext ω; simp
  have rest : P.real {ω | 0 ≤ M.move ω} = 1 - M.adverse := by rw [other, probReal_compl_eq_one_sub M.bad_measurable, adverse]
  conv_lhs => rw [M.split_fill]
  rw [measureReal_union M.split_disjoint (M.fill_measurable.inter M.good_measurable), good, rest, measureReal_congr M.bad_filled, adverse]

/-- The average move at a fill for moves of any size: `rate` times the average move of the market, minus the part of the losses that a blind coin
would have avoided, divided by the chance of a fill. -/
theorem drift_eq : M.drift = (M.rate * ∫ ω, M.move ω ∂P - (1 - M.rate) * M.loss) / (M.adverse + M.rate * (1 - M.adverse)) := by
  have int : ∀ s, IntegrableOn M.move s P := fun s => M.move_integrable.integrableOn
  have all : ∫ ω, M.move ω ∂P = -M.loss + ∫ ω in {ω | 0 ≤ M.move ω}, M.move ω ∂P := by
    have other : {ω | 0 ≤ M.move ω} = {ω | M.move ω < 0}ᶜ := by ext ω; simp
    rw [← M.loss_eq, other, integral_add_compl M.bad_measurable M.move_integrable]
  have filled : ∫ ω in M.fill, M.move ω ∂P = -M.loss + M.rate * ∫ ω in {ω | 0 ≤ M.move ω}, M.move ω ∂P := by
    conv_lhs => rw [M.split_fill]
    rw [setIntegral_union M.split_disjoint (M.fill_measurable.inter M.good_measurable) (int _) (int _), M.good_moves,
      setIntegral_congr_set M.bad_filled, M.loss_eq]
  rw [← M.chance_of_fill, drift, ProbabilityTheory.cond, integral_smul_measure, filled, smul_eq_mul, ENNReal.toReal_inv, all, measureReal_def,
    div_eq_inv_mul]
  ring

/-- **Equation (3).** When the price moves by one step at most, up with chance `up` and down with chance `down`, the average move at
the fill of a buy order is `(R P(U) - P(D)) / P(f)`. It is below zero exactly when `R P(U) < P(D)`, so always when both
directions are equally likely and `R < 1`. -/
theorem equation_three {up down : ℝ} (one_step : ∀ᵐ ω ∂P, M.move ω = 1 ∨ M.move ω = 0 ∨ M.move ω = -1)
    (rises : P.real {ω | M.move ω = 1} = up) (falls : P.real {ω | M.move ω = -1} = down) (moves : 0 < down) :
    M.drift = (M.rate * up - down) / (down + M.rate * (1 - down)) ∧ (M.drift < 0 ↔ M.rate * up < down) := by
  have down_set : ({ω | M.move ω < 0} : Set Ω) =ᵐ[P] {ω | M.move ω = -1} := by
    refine Filter.eventuallyEqSet_iff.2 ?_
    filter_upwards [one_step] with ω h
    refine ⟨fun (x : M.move ω < 0) => ?_, fun (x : M.move ω = -1) => ?_⟩
    · rcases h with h | h | h
      · linarith
      · linarith
      · exact h
    · linarith
  have chance : M.adverse = down := by rw [adverse, measureReal_congr down_set, falls]
  have down_meas : MeasurableSet {ω | M.move ω = -1} := M.move_measurable (measurableSet_singleton _)
  have up_meas : MeasurableSet {ω | M.move ω = 1} := M.move_measurable (measurableSet_singleton _)
  have lost : M.loss = down := by
    have : (fun ω => max (-M.move ω) 0) =ᵐ[P] {ω | M.move ω = -1}.indicator fun _ => (1 : ℝ) := by
      filter_upwards [one_step] with ω h
      rcases h with h | h | h
      · simp [indicator, h, show ¬(1 : ℝ) = -1 by norm_num]
      · simp [indicator, h]
      · simp [indicator, h]
    rw [loss, integral_congr_ae this, integral_indicator down_meas, setIntegral_const, falls]
    simp
  have mean : ∫ ω, M.move ω ∂P = up - down := by
    have : M.move =ᵐ[P] fun ω => {ω | M.move ω = 1}.indicator (fun _ => (1 : ℝ)) ω - {ω | M.move ω = -1}.indicator (fun _ => (1 : ℝ)) ω := by
      filter_upwards [one_step] with ω h
      rcases h with h | h | h <;> simp [indicator, h] <;> norm_num
    rw [integral_congr_ae this, integral_sub ((integrable_const _).indicator up_meas) ((integrable_const _).indicator down_meas),
      integral_indicator up_meas, integral_indicator down_meas, setIntegral_const, setIntegral_const, rises, falls]
    simp
  have small : down ≤ 1 := falls ▸ measureReal_le_one
  have positive : 0 < down + M.rate * (1 - down) := add_pos_of_pos_of_nonneg moves (mul_nonneg M.rate_nonneg (by linarith))
  have value : M.drift = (M.rate * up - down) / (down + M.rate * (1 - down)) := by
    rw [drift_eq, chance, lost, mean]
    congr 1
    ring
  refine ⟨value, ?_⟩
  rw [value, div_neg_iff]
  constructor
  · rintro (h | h)
    · exact absurd h.2 (not_lt.2 positive.le)
    · linarith [h.1]
  · exact fun h => Or.inr ⟨by linarith, positive⟩

/-- **A test with blind fills is too good.** Fill the same orders with a coin that does not look at the move, as in the models that the paper
criticises (its techniques 1 and 2). In a fair market that test shows the whole half-spread, less the fee, as profit. The true profit is smaller by
`(1 - R)` times the average loss, divided by the chance of a fill, whatever the coin of the test. -/
theorem blind_test_is_too_good (fair : ∫ ω, M.move ω ∂P = 0) (some_luck : M.rate < 1) (falls : 0 < M.loss) (chance : 0 < M.adverse)
    {blind : Set Ω} (_some_fills : P blind ≠ 0) (independent : ∫ ω in blind, M.move ω ∂P = P.real blind * ∫ ω, M.move ω ∂P) (half fee : ℝ) :
    half + (∫ ω, M.move ω ∂P[|blind]) - fee = half - fee
      ∧ (half - fee) - M.profit half fee = (1 - M.rate) * M.loss / (M.adverse + M.rate * (1 - M.adverse)) ∧ M.profit half fee < half - fee := by
  have none : ∫ ω, M.move ω ∂P[|blind] = 0 := by
    rw [ProbabilityTheory.cond, integral_smul_measure, independent, fair]
    simp
  have below : M.adverse ≤ 1 := measureReal_le_one
  have positive : 0 < M.adverse + M.rate * (1 - M.adverse) := add_pos_of_pos_of_nonneg chance (mul_nonneg M.rate_nonneg (by linarith))
  have gap : (half - fee) - M.profit half fee = (1 - M.rate) * M.loss / (M.adverse + M.rate * (1 - M.adverse)) := by
    rw [profit, drift_eq, fair]
    ring
  have : 0 < (1 - M.rate) * M.loss / (M.adverse + M.rate * (1 - M.adverse)) := div_pos (mul_pos (by linarith) falls) positive
  exact ⟨by rw [none]; ring, gap, by linarith⟩

/-- **When does a waiting order earn?** In a fair market, with a fee below the half-spread, exactly when it is filled often enough while the
price does not turn against it: `R` must exceed a threshold that grows with the losses. With a fee as high as the half-spread, no
place in the queue helps, as long as some moves pass the order and `R < 1`. -/
theorem maker_earns_iff (fair : ∫ ω, M.move ω ∂P = 0) (falls : 0 < M.loss) (chance : 0 < M.adverse) (half fee : ℝ) :
    (fee < half → (0 < M.profit half fee ↔ (M.loss - (half - fee) * M.adverse) / (M.loss + (half - fee) * (1 - M.adverse)) < M.rate))
      ∧ (half ≤ fee → M.rate < 1 → M.profit half fee < 0) := by
  have below : M.adverse ≤ 1 := measureReal_le_one
  have positive : 0 < M.adverse + M.rate * (1 - M.adverse) := add_pos_of_pos_of_nonneg chance (mul_nonneg M.rate_nonneg (by linarith))
  have value : M.profit half fee = ((half - fee) * (M.adverse + M.rate * (1 - M.adverse)) - (1 - M.rate) * M.loss)
      / (M.adverse + M.rate * (1 - M.adverse)) := by
    rw [profit, drift_eq, fair]
    field_simp
    ring
  constructor
  · intro margin
    have bottom : 0 < M.loss + (half - fee) * (1 - M.adverse) :=
      add_pos_of_pos_of_nonneg falls (mul_nonneg (by linarith) (by linarith))
    rw [value, div_pos_iff_of_pos_right positive, div_lt_iff₀ bottom]
    constructor <;> intro h <;> nlinarith
  · intro dear unsure
    rw [value]
    refine div_neg_of_neg_of_pos ?_ positive
    have a : (half - fee) * (M.adverse + M.rate * (1 - M.adverse)) ≤ 0 := mul_nonpos_of_nonpos_of_nonneg (by linarith) positive.le
    have b : 0 < (1 - M.rate) * M.loss := mul_pos (by linarith) falls
    linarith

/-- The market of the paper: moves of one step, a half-spread of half a step, no fee. The order earns exactly when the chance of a fill
without an adverse move exceeds `P(D) / (1 + P(D))`, which is nearly `P(D)` itself. -/
theorem one_step_threshold (fair : ∫ ω, M.move ω ∂P = 0) (one_step : M.loss = M.adverse) (chance : 0 < M.adverse) :
    0 < M.profit (1 / 2) 0 ↔ M.adverse / (1 + M.adverse) < M.rate := by
  rw [(M.maker_earns_iff fair (one_step ▸ chance) chance (1 / 2) 0).1 (by norm_num), one_step]
  have : (M.adverse - (1 / 2 - 0) * M.adverse) / (M.adverse + (1 / 2 - 0) * (1 - M.adverse)) = M.adverse / (1 + M.adverse) := by
    have a : (1 : ℝ) + M.adverse ≠ 0 := by linarith
    have b : M.adverse + (1 / 2 - 0) * (1 - M.adverse) ≠ 0 := by linarith
    rw [div_eq_div_iff b a]
    ring
  rw [this]

end Market

end NegativeDrift
