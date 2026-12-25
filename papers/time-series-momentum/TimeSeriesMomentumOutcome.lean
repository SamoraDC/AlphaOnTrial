module

public import Mathlib.Basic.Real.Sign
public import Common
public import TimeSeriesMomentum

/-!
# Moskowitz, Ooi and Pedersen (2012) after the sample: what must have been lost

Equation (7) is about a rule that holds more of a market the more it moved. The rule that was traded, and measured here, uses only the sign of the
past year and divides by volatility. Its gain is split here into what the trends paid and a part that needs no trend. The split says when the rule
covers its costs, which causes a fall in the gain can have, and what the measured fall means for the trends.
-/

@[expose] public section

open MeasureTheory Common TimeSeriesMomentum

namespace TimeSeriesMomentumOutcome

variable {Ω Ω' Asset : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] [Fintype Asset] {P : Measure Ω} {P' : Measure Ω'}

/-- The markets as the rule trades them: `past` is the return of twelve months in units of the market's volatility, `next` the return of the next
month on a position of the size that the rule takes, 40% divided by the volatility. In market `i` the next month brings `drift i` whatever happened
before, and `follow i` times the move of the past year: the share of the move that continues, with the 40% counted in. What remains may depend on
the past in any way, as long as on average it does not move together with the direction of that past. `a_share_exists` shows that this excludes no
market, whatever is taken for the drift; the natural choice is the average month after a year without a move. Expected returns may change over time,
but whatever then moves together with the direction of the past year counts as trend. -/
structure Trends (P : Measure Ω) (Asset : Type*) where
  past : Asset → Ω → ℝ
  next : Asset → Ω → ℝ
  drift : Asset → ℝ
  follow : Asset → ℝ
  past_measurable : ∀ i, Measurable (past i)
  past_integrable : ∀ i, Integrable (past i) P
  next_integrable : ∀ i, Integrable (next i) P
  rest : ∀ i, ∫ ω, Real.sign (past i ω) * (next i ω - (drift i + follow i * past i ω)) ∂P = 0

namespace Trends

/-- How far a market moves in a year on average, up or down, in units of its volatility. -/
noncomputable def size (M : Trends P Asset) (i : Asset) : ℝ := ∫ ω, |M.past i ω| ∂P

/-- How much more often the rule holds a market than it bets against it. -/
noncomputable def tilt (M : Trends P Asset) (i : Asset) : ℝ := P.real {ω | 0 < M.past i ω} - P.real {ω | M.past i ω < 0}

/-- Expected gain of the rule: long after a year that rose, short after one that fell, the same risk in every market. -/
noncomputable def gain (M : Trends P Asset) : ℝ := ∫ ω, average (fun i => Real.sign (M.past i ω) * M.next i ω) ∂P

/-- What the trends pay: the share of a move that continues, times the size of the moves. -/
noncomputable def trend (M : Trends P Asset) : ℝ := average fun i => M.follow i * M.size i

/-- What needs no trend: the drift in the direction that the rule takes more often. It is below zero if the rule mostly bets against the drift. -/
noncomputable def steady (M : Trends P Asset) : ℝ := average fun i => M.drift i * M.tilt i

end Trends

theorem sign_measurable : Measurable Real.sign :=
  Measurable.ite measurableSet_Iio measurable_const (Measurable.ite measurableSet_Ioi measurable_const measurable_const)

theorem sign_bounded (x : ℝ) : ‖Real.sign x‖ ≤ 1 := by
  rcases Real.sign_apply_eq x with h | h | h <;> simp [h]

theorem sign_mul_self (x : ℝ) : Real.sign x * x = |x| := by
  rcases lt_trichotomy x 0 with h | rfl | h
  · rw [Real.sign_of_neg h, abs_of_neg h]; ring
  · simp
  · rw [Real.sign_of_pos h, abs_of_pos h]; ring

/-- A bet on the direction of the past year has a finite average if the return has one. -/
theorem bet_integrable {past next : Ω → ℝ} (measurable : Measurable past) (integrable : Integrable next P) :
    Integrable (fun ω => Real.sign (past ω) * next ω) P :=
  integrable.bdd_mul (sign_measurable.comp measurable).aestronglyMeasurable (Filter.Eventually.of_forall fun _ => sign_bounded _)

theorem mean_sign [IsProbabilityMeasure P] {past : Ω → ℝ} (measurable : Measurable past) :
    ∫ ω, Real.sign (past ω) ∂P = P.real {ω | 0 < past ω} - P.real {ω | past ω < 0} := by
  have up : MeasurableSet {ω | 0 < past ω} := measurable measurableSet_Ioi
  have down : MeasurableSet {ω | past ω < 0} := measurable measurableSet_Iio
  have shape : (fun ω => Real.sign (past ω)) = fun ω =>
      {ω | 0 < past ω}.indicator (fun _ => (1 : ℝ)) ω - {ω | past ω < 0}.indicator (fun _ => (1 : ℝ)) ω := by
    funext ω
    rcases lt_trichotomy (past ω) 0 with h | h | h
    · simp [Real.sign_of_neg h, h, h.not_gt]
    · simp [h]
    · simp [Real.sign_of_pos h, h, h.not_gt]
  rw [shape, integral_sub ((integrable_const _).indicator up) ((integrable_const _).indicator down), integral_indicator_const _ up,
    integral_indicator_const _ down]
  simp

/-- The bet on what the drift and the share of the past move leave unexplained. -/
theorem unexplained [IsProbabilityMeasure P] {past next : Ω → ℝ} (measurable : Measurable past) (past_int : Integrable past P)
    (next_int : Integrable next P) (drift follow : ℝ) :
    ∫ ω, Real.sign (past ω) * (next ω - (drift + follow * past ω)) ∂P = ∫ ω, Real.sign (past ω) * next ω ∂P
      - (follow * ∫ ω, |past ω| ∂P + drift * (P.real {ω | 0 < past ω} - P.real {ω | past ω < 0})) := by
  have shape : (fun ω => Real.sign (past ω) * (next ω - (drift + follow * past ω)))
      = fun ω => Real.sign (past ω) * next ω - (follow * |past ω| + drift * Real.sign (past ω)) := by
    funext ω
    rw [← sign_mul_self]
    ring
  have direction : Integrable (fun ω => Real.sign (past ω)) P := by simpa using bet_integrable measurable (integrable_const (1 : ℝ))
  have moves : Integrable (fun ω => follow * |past ω|) P := past_int.abs.const_mul _
  have both : Integrable (fun ω => follow * |past ω| + drift * Real.sign (past ω)) P := moves.add (direction.const_mul _)
  rw [shape, integral_sub (bet_integrable measurable next_int) both,
    integral_add moves (direction.const_mul _), integral_const_mul, integral_const_mul, mean_sign measurable]

/-- The assumption `rest` excludes nothing: whatever drift one takes, every market that moves at all has a share that satisfies it. -/
theorem a_share_exists [IsProbabilityMeasure P] {past next : Ω → ℝ} (measurable : Measurable past) (past_int : Integrable past P)
    (next_int : Integrable next P) (moves : 0 < ∫ ω, |past ω| ∂P) (drift : ℝ) :
    ∃ follow, ∫ ω, Real.sign (past ω) * (next ω - (drift + follow * past ω)) ∂P = 0 := by
  refine ⟨((∫ ω, Real.sign (past ω) * next ω ∂P) - drift * (P.real {ω | 0 < past ω} - P.real {ω | past ω < 0})) / ∫ ω, |past ω| ∂P, ?_⟩
  rw [unexplained measurable past_int next_int]
  field_simp
  ring

/-- **What the traded rule earns, and when it pays.** The average of share times size of move over all markets, plus a part that needs no
trend: the drift, times how much more often the rule is long than short. So it covers its costs exactly when the trends pay more than the costs, less
that part. Any number of markets, related in any way. -/
theorem traded_rule_pays_iff [IsProbabilityMeasure P] (M : Trends P Asset) (cost : ℝ) :
    M.gain = M.trend + M.steady ∧ (cost < M.gain ↔ cost - M.steady < M.trend) := by
  have one (i : Asset) : ∫ ω, Real.sign (M.past i ω) * M.next i ω ∂P = M.follow i * M.size i + M.drift i * M.tilt i := by
    have rest := M.rest i
    rw [unexplained (M.past_measurable i) (M.past_integrable i) (M.next_integrable i)] at rest
    simp only [Trends.size, Trends.tilt]
    linarith
  have split : M.gain = M.trend + M.steady := by
    simp only [Trends.gain, Trends.trend, Trends.steady, average]
    rw [integral_div, integral_finsetSum _ fun i _ => bet_integrable (M.past_measurable i) (M.next_integrable i)]
    simp only [one, Finset.sum_add_distrib, add_div]
  exact ⟨split, by rw [split, sub_lt_iff_lt_add]⟩

/-- **What a fall in the gain can come from.** The same markets in two periods. The rule loses because a smaller share of a move continues, because
markets move less relative to their volatility, or because the part that needs no trend is smaller. There is no fourth cause before costs. The loss
of share is weighted with the old moves and the loss of size with the new share; the other way round would do as well. -/
theorem three_causes_of_a_loss [IsProbabilityMeasure P] [IsProbabilityMeasure P'] (sample : Trends P Asset) (later : Trends P' Asset) :
    sample.gain - later.gain = (average fun i => (sample.follow i - later.follow i) * sample.size i)
      + (average fun i => later.follow i * (sample.size i - later.size i)) + (sample.steady - later.steady) := by
  rw [(traded_rule_pays_iff sample 0).1, (traded_rule_pays_iff later 0).1]
  simp only [Trends.trend, average, sub_mul, mul_sub, Finset.sum_sub_distrib]
  ring

-- measured: gain.in_sample.estimate
/-- Gain of the rule in the sample before costs, percent per month. -/
noncomputable def sampleGain : ℝ := 1.42295
-- measured: gain.after_sample.estimate
/-- Its gain after the sample. -/
noncomputable def laterGain : ℝ := 0.437593
-- measured: gain.after_sample.details.cost
/-- The cost of the rule after the sample, as the design estimates it. -/
noncomputable def laterCost : ℝ := 0.246781
-- measured: gain.after_sample.n
/-- Months after the sample. -/
noncomputable def months : ℝ := 197
-- measured: gain.after_sample.net.t
/-- The t-value of the later gain after costs. -/
noncomputable def netT : ℝ := 0.822817

/-- **What the measured fall means.** Suppose that the measured averages are the true ones and that the part that needs no trend, `steady`, was the
same in both periods and not negative. Then the trends pay at most 31% of what they paid. This is a loss only if they had paid something, that is
if `steady` was below 1.42295. If `steady` was 0.437593 or more, the trends pay nothing any more; alone they cover the costs only if it was below
0.190812. If the trends had paid something and in every market the share fell to `a` times and the moves to `s` times what they were, then `a * s` is at most 0.31. -/
theorem what_is_left_of_the_trends [IsProbabilityMeasure P] [IsProbabilityMeasure P'] (sample : Trends P Asset) (later : Trends P' Asset)
    (same : later.steady = sample.steady) (helps : 0 ≤ sample.steady) (before : sample.gain = sampleGain) (after : later.gain = laterGain) :
    later.trend ≤ 0.31 * sample.trend
      ∧ (0 < sample.trend ↔ sample.steady < 1.42295)
      ∧ (later.trend ≤ 0 ↔ 0.437593 ≤ sample.steady)
      ∧ (laterCost < later.trend ↔ sample.steady < 0.190812)
      ∧ ∀ a s : ℝ, 0 < sample.trend → (∀ i, later.follow i = a * sample.follow i) → (∀ i, later.size i = s * sample.size i) → a * s ≤ 0.31 := by
  rw [(traded_rule_pays_iff sample 0).1, sampleGain] at before
  rw [(traded_rule_pays_iff later 0).1, same, laterGain] at after
  have left : later.trend ≤ 0.31 * sample.trend := by linarith
  refine ⟨left, ?_, ?_, ?_, fun a s paid share moves => ?_⟩
  · constructor <;> intro h <;> linarith
  · constructor <;> intro h <;> linarith
  · rw [laterCost]
    constructor <;> intro h <;> linarith
  · have product : later.trend = a * s * sample.trend := by
      simp only [Trends.trend, average, share, moves, ← mul_div_assoc, Finset.mul_sum]
      congr 1
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [product] at left
    exact le_of_mul_le_mul_right left paid

/-- The hypotheses can hold together, whatever the gain: one market whose past year is 1 or -1 with equal chance and whose next month is `g`
times it. -/
theorem example_market (g : ℝ) : ∃ (P : Measure ℝ) (_ : IsProbabilityMeasure P) (M : Trends P Unit), M.steady = 0 ∧ M.gain = g := by
  let P : Measure ℝ := (1 / 2 : ENNReal) • Measure.dirac (-1) + (1 / 2 : ENNReal) • Measure.dirac 1
  have probability : IsProbabilityMeasure P := ⟨by simp [P, ENNReal.inv_two_add_inv_two]⟩
  have finite : Integrable (fun x : ℝ => x) P :=
    ((integrable_dirac (by simp)).smul_measure (by simp)).add_measure ((integrable_dirac (by simp)).smul_measure (by simp))
  let M : Trends P Unit :=
    { past := fun _ x => x, next := fun _ x => g * x, drift := fun _ => 0, follow := fun _ => g, past_measurable := fun _ => measurable_id
      past_integrable := fun _ => finite, next_integrable := fun _ => finite.const_mul g, rest := fun _ => by simp }
  have none : M.steady = 0 := by simp [Trends.steady, average, M]
  have moves : ∫ x : ℝ, |x| ∂P = 1 := by
    rw [integral_add_measure ((integrable_dirac (by simp)).smul_measure (by simp)) ((integrable_dirac (by simp)).smul_measure (by simp))]
    simp
    norm_num
  refine ⟨P, probability, M, none, ?_⟩
  rw [(traded_rule_pays_iff M 0).1, none]
  simp [Trends.trend, Trends.size, average, M, moves]

/-- If the gain after costs is what the later months show, and varies as they do, it takes more than 1160 months, over 96 years, until a t-value of
two can be expected. -/
theorem a_century_to_tell {mean σ m : ℝ} (positive : 0 < mean) (noise : 0 < σ) (time : 0 ≤ m)
    (seen : expectedT mean σ months = netT) (clear : 2 ≤ expectedT mean σ m) : 1160 < m := by
  have := (observations_needed (n := months) positive noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, netT]

end TimeSeriesMomentumOutcome
