module

public import Common
public import NextTradeSign

/-!
# Muni Toke and Yoshida (2020) on crypto futures: who can use a forecast of the next side?

The forecast is good and the price does go with it, but only a little. Three traders may want to use it, and each has a condition of their own.

1. Whoever trades because of the forecast pays a round trip for it. If the price moves less than the cost, they lose at least the difference, however
   often they are right (`always_right_still_loses`).
2. Whoever has to trade anyway pays the cost with or without the forecast. So the cost drops out, and a much lower share of hits is enough
   (`cost_drops_out`).
3. Whoever waits in the book can withdraw the quotes that the forecast calls dangerous. This earns money exactly when one of the classes that the
   forecast can tell apart earns money (`some_class_must_earn`).

The last theorem puts the measured numbers into the three conditions. Amounts are in basis points.
-/

@[expose] public section

open MeasureTheory Set NextTradeSign

namespace NextTradeSignOutcome

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω}

section Taker

variable [IsProbabilityMeasure μ] {side forecast : Ω → ℝ} {A : Set Ω}

/-- **However often the forecast is right.** Somebody trades with the forecast at the moments `A`, closes after the horizon `h` and pays `cost` for
the round trip. `reach` is an upper bound for how far the price goes their way on average, both after a hit and after a miss (a miss can also bring a
move in their favour). Then they lose at least `cost - reach` per trade, whatever the share of hits, at every horizon. The distribution of the moves
is free, and no fair price is assumed. -/
theorem always_right_still_loses {Horizon : Type*} {move : Horizon → Ω → ℝ} (side_meas : Measurable side) (forecast_meas : Measurable forecast)
    (two : ∀ ω, side ω = 1 ∨ side ω = -1) (names : ∀ ω, forecast ω = 1 ∨ forecast ω = -1) (int : ∀ h, Integrable (move h) μ)
    (moments : MeasurableSet A) {cost reach : ℝ} (after_hit : ∀ h, follows μ side (move h) (A ∩ hit side forecast) ≤ reach)
    (after_miss : ∀ h, -follows μ side (move h) (A \ hit side forecast) ≤ reach) (h : Horizon) :
    ∫ ω in A, (forecast ω * move h ω - cost) ∂μ ≤ -(cost - reach) * μ.real A := by
  have int' : Integrable (fun ω => forecast ω * move h ω) μ :=
    (int h).bdd_mul (c := 1) forecast_meas.aestronglyMeasurable (.of_forall fun ω => by rcases names ω with h | h <;> simp [h])
  have all : μ.real (A ∩ hit side forecast) + μ.real (A \ hit side forecast) = μ.real A :=
    measureReal_inter_add_sdiff (measurableSet_eq_fun side_meas forecast_meas)
  rw [integral_sub int'.integrableOn (integrable_const _).integrableOn, follower side_meas forecast_meas two names (int h) moments,
    setIntegral_const, smul_eq_mul, ← all]
  have a := mul_le_mul_of_nonneg_left (after_hit h) (measureReal_nonneg (μ := μ) (s := A ∩ hit side forecast))
  have b := mul_le_mul_of_nonneg_left (after_miss h) (measureReal_nonneg (μ := μ) (s := A \ hit side forecast))
  linarith

/-- What somebody who has to trade one unit in the direction `need` (1: buy, -1: sell) pays, compared with the price of now: the cost, and the move of
the price if they wait. -/
noncomputable def bill (need move cost : Ω → ℝ) (waits : Set Ω) (ω : Ω) : ℝ := cost ω + waits.indicator (fun ω => need ω * move ω) ω

/-- **Whoever has to trade anyway does not pay for the forecast.** They must buy or sell, now or a little later. The rule: trade now if the forecast
points where they have to go, otherwise wait. What the rule saves compared with always trading now and what it saves compared with always waiting add
up to what a follower of the forecast earns before costs. Any cost drops out if it is the same now and later, even one that is random and differs
between moments. So the rule beats the average of the two habits exactly when the share of hits, times the two moves together, exceeds the move after
a miss alone. -/
theorem cost_drops_out {move need cost : Ω → ℝ} (side_meas : Measurable side) (forecast_meas : Measurable forecast) (need_meas : Measurable need)
    (two : ∀ ω, side ω = 1 ∨ side ω = -1) (names : ∀ ω, forecast ω = 1 ∨ forecast ω = -1) (must : ∀ ω, need ω = 1 ∨ need ω = -1)
    (int : Integrable move μ) (cost_int : Integrable cost μ) (moments : MeasurableSet A) (some : 0 < μ.real A) :
    (∫ ω in A, bill need move cost ∅ ω ∂μ - ∫ ω in A, bill need move cost {ω | forecast ω ≠ need ω} ω ∂μ)
        + (∫ ω in A, bill need move cost univ ω ∂μ - ∫ ω in A, bill need move cost {ω | forecast ω ≠ need ω} ω ∂μ)
      = ∫ ω in A, forecast ω * move ω ∂μ ∧
    (0 < ∫ ω in A, forecast ω * move ω ∂μ ↔ follows μ side move (A \ hit side forecast)
      < hitRate μ side forecast A * (follows μ side move (A ∩ hit side forecast) + follows μ side move (A \ hit side forecast))) := by
  have needed : Integrable (fun ω => need ω * move ω) μ :=
    int.bdd_mul (c := 1) need_meas.aestronglyMeasurable (.of_forall fun ω => by rcases must ω with h | h <;> simp [h])
  have wait : MeasurableSet {ω | forecast ω ≠ need ω} := (measurableSet_eq_fun forecast_meas need_meas).compl
  have bill_int {W : Set Ω} (hW : MeasurableSet W) : IntegrableOn (bill need move cost W) A μ := (cost_int.add (needed.indicator hW)).integrableOn
  constructor
  · have first : IntegrableOn (fun ω => bill need move cost ∅ ω - bill need move cost {ω | forecast ω ≠ need ω} ω) A μ :=
      (bill_int .empty).sub (bill_int wait)
    have second : IntegrableOn (fun ω => bill need move cost univ ω - bill need move cost {ω | forecast ω ≠ need ω} ω) A μ :=
      (bill_int .univ).sub (bill_int wait)
    rw [← integral_sub (bill_int .empty) (bill_int wait), ← integral_sub (bill_int .univ) (bill_int wait), ← integral_add first second]
    refine integral_congr_ae (.of_forall fun ω => ?_)
    rcases names ω with a | a <;> rcases must ω with b | b <;> norm_num [bill, indicator, a, b]
  · simpa using taker_gains_iff side_meas forecast_meas two names int moments some 0

/-- The conditions can hold together, and one of the two traders can lose while the other saves: a forecast that is always right, a price that goes 1
with it, and a round trip that costs 3. The follower loses 2 per trade, and somebody who has to trade anyway saves. -/
example : ∃ (μ : Measure Unit) (_ : IsProbabilityMeasure μ) (side forecast move : Unit → ℝ), hitRate μ side forecast univ = 1 ∧
    follows μ side move (univ ∩ hit side forecast) = 1 ∧ ∫ ω in univ, (forecast ω * move ω - 3) ∂μ = -2 ∧ 0 < ∫ ω in univ, forecast ω * move ω ∂μ := by
  refine ⟨.dirac (), inferInstance, 1, 1, 1, ?_, ?_, ?_, ?_⟩ <;> norm_num [hitRate, follows, hit, measureReal_def]

end Taker

section Maker

variable {Class : Type*} [Fintype Class] [MeasurableSpace Class] [MeasurableSingletonClass Class]

/-- What a rule keeps is a mix of the classes that it can tell apart. -/
theorem kept_is_a_mix {gain : Ω → ℝ} {class_of : Ω → Class} (int : Integrable gain μ) (meas : Measurable class_of) (keep : Class → ℝ) :
    ∫ ω, keep (class_of ω) * gain ω ∂μ = ∑ c, keep c * ∫ ω in class_of ⁻¹' {c}, gain ω ∂μ := by
  classical
  have split : (fun ω => keep (class_of ω) * gain ω) = fun ω => ∑ c, keep c * (class_of ⁻¹' {c}).indicator gain ω := by
    funext ω
    rw [Finset.sum_eq_single (class_of ω) (fun c _ other => by simp [indicator, Ne.symm other]) (by simp)]
    simp [indicator]
  have each (c : Class) : MeasurableSet (class_of ⁻¹' {c}) := meas (measurableSet_singleton c)
  rw [split, integral_finsetSum _ fun c _ => (int.indicator (each c)).const_mul _]
  exact Finset.sum_congr rfl fun c _ => by rw [integral_const_mul, integral_indicator (each c)]

/-- **A forecast saves the maker only if one of its classes earns.** `μ` counts the fills of a maker who always quotes, `gain` is what each brings,
however it is distributed. The forecast sorts the quotes into any number of classes, such as "expected to be hit with 80%". A rule keeps the share
`keep c` of the quotes in class `c` and withdraws the others.

1. Some rule earns exactly when some class earns on average.
2. If no class brings more than `best` per fill, no rule does.

Assumed: a quote that is kept is filled as before, whatever happens to the others. -/
theorem some_class_must_earn [IsFiniteMeasure μ] {gain : Ω → ℝ} {class_of : Ω → Class} (int : Integrable gain μ) (meas : Measurable class_of) :
    ((∃ keep : Class → ℝ, (∀ c, 0 ≤ keep c ∧ keep c ≤ 1) ∧ 0 < ∫ ω, keep (class_of ω) * gain ω ∂μ) ↔ ∃ c, 0 < ∫ ω in class_of ⁻¹' {c}, gain ω ∂μ) ∧
    ∀ best : ℝ, (∀ c, ∫ ω in class_of ⁻¹' {c}, gain ω ∂μ ≤ best * μ.real (class_of ⁻¹' {c})) → ∀ keep : Class → ℝ, (∀ c, 0 ≤ keep c) →
      ∫ ω, keep (class_of ω) * gain ω ∂μ ≤ best * ∫ ω, keep (class_of ω) ∂μ := by
  classical
  refine ⟨⟨fun ⟨keep, share, earns⟩ => ?_, fun ⟨c, earns⟩ => ⟨fun d => if d = c then 1 else 0, fun d => by beta_reduce; split_ifs <;> norm_num, ?_⟩⟩,
    fun best limit keep share => ?_⟩
  · by_contra! none
    rw [kept_is_a_mix int meas] at earns
    exact absurd earns (not_lt.2 (Finset.sum_nonpos fun c _ => mul_nonpos_of_nonneg_of_nonpos (share c).1 (none c)))
  · rw [kept_is_a_mix int meas fun d => if d = c then 1 else 0]
    simpa using earns
  · have number := kept_is_a_mix (μ := μ) (gain := fun _ => 1) (integrable_const _) meas keep
    simp only [mul_one, integral_const, smul_eq_mul, measureReal_restrict_apply_univ] at number
    rw [kept_is_a_mix int meas, number, Finset.mul_sum]
    exact Finset.sum_le_sum fun c _ => (mul_le_mul_of_nonneg_left (limit c) (share c)).trans_eq (by ring)

end Maker

/-! ## The later days, June 2023 to December 2026, averages of eight contracts, ten seconds after the order or the fill -/

-- measured: worth[Probability of the model = 90% or more][Price with the forecast after a hit, bp]
noncomputable def sureHit : ℝ := 2.79347
-- measured: worth[Probability of the model = 90% or more][Price against it after a miss, bp]
/-- Below zero: even after a miss the price moved a little in the direction of the forecast. -/
noncomputable def sureMiss : ℝ := -0.335942
-- measured: worth[Probability of the model = 90% or more][Cost of a round trip, bp]
/-- The book for 10,000 dollars and two fees of a regular client. -/
noncomputable def roundTrip : ℝ := 22.5381
-- measured: worth[Probability of the model = 70 to 80%][Price with the forecast after a hit, bp]
noncomputable def usualHit : ℝ := 2.26884
-- measured: worth[Probability of the model = 70 to 80%][Price against it after a miss, bp]
noncomputable def usualMiss : ℝ := 0.667013
-- measured: worth[Probability of the model = 70 to 80%][Hits %]
noncomputable def usualRate : ℝ := 74.8586
-- measured: quotes[Waiting orders = On the side that the model expects to be hit][Filled: front]
/-- Profit per fill of the first in the queue, before fees, on the side that the model expects to be hit. -/
noncomputable def firstExpected : ℝ := -1.12613
-- measured: quotes[Waiting orders = On the other side][Filled: front]
noncomputable def firstOther : ℝ := -0.698838
-- measured: quotes[Waiting orders = On the side that the model expects to be hit][Filled: back]
/-- The same for the last in the queue. -/
noncomputable def lastExpected : ℝ := -1.76275
-- measured: quotes[Waiting orders = On the other side][Filled: back]
noncomputable def lastOther : ℝ := -1.59137

/-- **The three traders with our numbers.** Take any market with these averages.

1. Following the forecasts that are at least 90% sure loses more than 19.7 basis points per round trip, at any share of hits.
2. Between 70% and 80% the follower would need more than 700% hits; somebody who has to trade anyway needs fewer than 23%, and about 75% are hits.
3. A maker whose rule looks only at which side the model expects to be hit loses at least 0.69 per fill as the first in the queue and 1.59 as the
   last, before fees. -/
theorem three_traders [IsProbabilityMeasure μ] :
    (∀ {side forecast move : Ω → ℝ} {A : Set Ω}, Measurable side → Measurable forecast → (∀ ω, side ω = 1 ∨ side ω = -1) →
      (∀ ω, forecast ω = 1 ∨ forecast ω = -1) → Integrable move μ → MeasurableSet A →
      follows μ side move (A ∩ hit side forecast) = sureHit → follows μ side move (A \ hit side forecast) = sureMiss →
      ∫ ω in A, (forecast ω * move ω - roundTrip) ∂μ ≤ -19.7 * μ.real A) ∧
    (7 < (usualMiss + roundTrip) / (usualHit + usualMiss) ∧ usualMiss / (usualHit + usualMiss) < 0.23 ∧ 0.23 < usualRate / 100) ∧
    (∀ {gain : Ω → ℝ} {expected : Ω → Bool}, Integrable gain μ → Measurable expected → ∀ keep : Bool → ℝ, (∀ c, 0 ≤ keep c) →
      (∫ ω in expected ⁻¹' {true}, gain ω ∂μ = firstExpected * μ.real (expected ⁻¹' {true}) →
        ∫ ω in expected ⁻¹' {false}, gain ω ∂μ = firstOther * μ.real (expected ⁻¹' {false}) →
        ∫ ω, keep (expected ω) * gain ω ∂μ ≤ -0.69 * ∫ ω, keep (expected ω) ∂μ) ∧
      (∫ ω in expected ⁻¹' {true}, gain ω ∂μ = lastExpected * μ.real (expected ⁻¹' {true}) →
        ∫ ω in expected ⁻¹' {false}, gain ω ∂μ = lastOther * μ.real (expected ⁻¹' {false}) →
        ∫ ω, keep (expected ω) * gain ω ∂μ ≤ -1.59 * ∫ ω, keep (expected ω) ∂μ)) := by
  refine ⟨fun {side forecast move A} s f two names int moments a b => ?_, by norm_num [usualMiss, usualHit, roundTrip, usualRate],
    fun {gain expected} int meas keep share => ⟨fun yes no => ?_, fun yes no => ?_⟩⟩
  · have := always_right_still_loses (move := fun _ : Unit => move) (cost := roundTrip) (reach := sureHit) s f two names (fun _ => int) moments
      (fun _ => a.le) (fun _ => by rw [b]; norm_num [sureHit, sureMiss]) ()
    refine this.trans (mul_le_mul_of_nonneg_right ?_ measureReal_nonneg)
    norm_num [sureHit, roundTrip]
  all_goals
    refine (some_class_must_earn int meas).2 _ (fun c => ?_) keep share
    have size (c : Bool) : 0 ≤ μ.real (expected ⁻¹' {c}) := measureReal_nonneg
    cases c
    · rw [no]
      exact mul_le_mul_of_nonneg_right (by norm_num [firstOther, lastOther]) (size _)
    · rw [yes]
      exact mul_le_mul_of_nonneg_right (by norm_num [firstExpected, lastExpected]) (size _)

end NextTradeSignOutcome
