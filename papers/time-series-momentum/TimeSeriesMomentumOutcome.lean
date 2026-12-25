module

public import Common
public import TimeSeriesMomentum

/-!
# Moskowitz, Ooi and Pedersen (2012) after the sample: what must have been lost

Equation (7) splits the gain of a trend follower into the continuation of each market's own past and a part that needs no trend.
Here it says when the rule covers its costs, and what a fall of the gain from one period to another means.
-/

@[expose] public section

open MeasureTheory Common TimeSeriesMomentum

namespace TimeSeriesMomentumOutcome

variable {Ω Ω' Asset : Type*} [MeasurableSpace Ω] [MeasurableSpace Ω'] [Fintype Asset]
variable {P : Measure Ω} [IsProbabilityMeasure P] {P' : Measure Ω'} [IsProbabilityMeasure P']

/-- How strongly markets, on average, continue their own past year. -/
noncomputable def continuation (M : Markets P Asset) : ℝ := average fun i => M.covariance i i

/-- The part of the gain that needs no trend: twelve times the average squared expected return. -/
noncomputable def reward (M : Markets P Asset) : ℝ := 12 * average fun i => M.mean i ^ 2

omit [IsProbabilityMeasure P] in
theorem reward_nonneg (M : Markets P Asset) : 0 ≤ reward M :=
  mul_nonneg (by norm_num) (div_nonneg (Finset.sum_nonneg fun _ _ => sq_nonneg _) (Nat.cast_nonneg _))

theorem gain_eq (M : Markets P Asset) : ∫ ω, M.trendGain ω ∂P = continuation M + reward M := trend_following_earns M

/-- The rule earns more than it costs exactly when markets continue their past by more than the costs, less the part that needs no trend. -/
theorem pays_after_costs_iff (M : Markets P Asset) (cost : ℝ) :
    cost < ∫ ω, M.trendGain ω ∂P ↔ cost - reward M < continuation M := by
  rw [gain_eq, sub_lt_iff_lt_add]

/-- The same markets in two periods. If their expected returns are the same in both, all that the rule loses is lost continuation. -/
theorem a_loss_is_lost_continuation (sample : Markets P Asset) (later : Markets P' Asset) (same : ∀ i, later.mean i = sample.mean i) :
    (∫ ω, sample.trendGain ω ∂P) - ∫ ω, later.trendGain ω ∂P' = continuation sample - continuation later := by
  have equal : reward later = reward sample := by simp only [reward, same]
  rw [gain_eq, gain_eq, equal]
  ring

-- measured: gain.in_sample.estimate
/-- Gain of the rule in the sample before costs, percent per month. -/
noncomputable def sampleGain : ℝ := 1.42295
-- measured: gain.after_sample.estimate
/-- Its gain after the sample. -/
noncomputable def laterGain : ℝ := 0.437593
-- measured: gain.after_sample.details.cost
/-- Its cost after the sample, as the design estimates it. -/
noncomputable def laterCost : ℝ := 0.246781
-- measured: gain.after_sample.n
/-- Months after the sample. -/
noncomputable def months : ℝ := 197
-- measured: gain.after_sample.net.t
/-- The t-value of the later gain after costs. -/
noncomputable def netT : ℝ := 0.822817

/-- Suppose that the rule of equation (7) earns what was measured and that expected returns did not change. Then no more than 31% of
the continuation is left, and it still covers the costs. The hypotheses can hold together: take one market without an expected return,
whose past year is 1 or -1 with equal chance and whose next month is the measured gain times its past year. -/
theorem two_thirds_of_the_continuation_are_gone (sample : Markets P Asset) (later : Markets P' Asset)
    (same : ∀ i, later.mean i = sample.mean i) (before : ∫ ω, sample.trendGain ω ∂P = sampleGain)
    (after : ∫ ω, later.trendGain ω ∂P' = laterGain) :
    continuation later ≤ 0.31 * continuation sample ∧ laterCost - reward later < continuation later := by
  have equal : reward later = reward sample := by simp only [reward, same]
  have positive := reward_nonneg sample
  constructor
  · rw [gain_eq] at before after
    rw [equal] at after
    norm_num [sampleGain, laterGain] at before after ⊢
    linarith
  · rw [← pays_after_costs_iff, after]
    norm_num [laterCost, laterGain]

/-- If the gain after costs is what the later months show, and swings as they do, it takes more than 1160 months, over 96 years, until it is
expected to reach a t-value of two. -/
theorem a_century_to_tell {mean σ m : ℝ} (positive : 0 < mean) (noise : 0 < σ) (time : 0 ≤ m)
    (seen : expectedT mean σ months = netT) (clear : 2 ≤ expectedT mean σ m) : 1160 < m := by
  have := (observations_needed (n := months) positive noise (by norm_num [months]) time (by norm_num : (0 : ℝ) < 2)).1 clear
  rw [seen] at this
  refine lt_of_lt_of_le ?_ this
  norm_num [months, netT]

end TimeSeriesMomentumOutcome
