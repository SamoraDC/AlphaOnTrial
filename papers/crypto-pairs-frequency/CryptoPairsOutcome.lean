module

public import Common

/-!
# Fil and Kristoufek (2020) after the sample: the round trip stopped paying, and the last delay that paid shrank

The paper finds that the same rule earns more the more often one looks. A round trip opens a pair and closes it again, which takes four trades. The
first two theorems say what a profit depends on: whether the average round trip gains more than it costs. Looking more often helps only if the added
round trips do so too. The other two apply the measured profits: they show on which side of this condition the profits lie, and how the last delay
that pays has changed.

The profits have an error, so the numbers describe these years and are not a law. In the study a dollar is spread over the pairs that were traded in a
period, so every round trip has a weight.
-/

@[expose] public section

namespace CryptoPairsOutcome

variable {Trip : Type*} [DecidableEq Trip]

/-- Profit of the round trips `s` with weights `w`, when each gains `gain i` between its prices and costs `cost i`. -/
def profit (s : Finset Trip) (w gain cost : Trip → ℝ) : ℝ := ∑ i ∈ s, w i * (gain i - cost i)

/-- Weighted average of `x` over the round trips. -/
noncomputable def average (s : Finset Trip) (w x : Trip → ℝ) : ℝ := (∑ i ∈ s, w i * x i) / ∑ i ∈ s, w i

omit [DecidableEq Trip] in
theorem profit_eq {s : Finset Trip} {w gain cost : Trip → ℝ} (traded : 0 < ∑ i ∈ s, w i) :
    profit s w gain cost = (∑ i ∈ s, w i) * (average s w gain - average s w cost) := by
  unfold profit average
  rw [mul_sub, mul_div_cancel₀ _ traded.ne', mul_div_cancel₀ _ traded.ne', ← Finset.sum_sub_distrib]
  exact Finset.sum_congr rfl fun i _ => by ring

omit [DecidableEq Trip] in
/-- **The condition between gain and loss.** The rule pays exactly when the average round trip gains more than it costs, however many there are. -/
theorem pays_iff_one_trip_pays {s : Finset Trip} {w gain cost : Trip → ℝ} (traded : 0 < ∑ i ∈ s, w i) :
    0 < profit s w gain cost ↔ average s w cost < average s w gain := by
  rw [profit_eq traded, mul_pos_iff_of_pos_left traded, sub_pos]

/-- **More round trips help only if the added ones pay for themselves.** If they do, they can even turn a loss into a profit; if not, they leave the
profit as it is or lower it. The theorem assumes that the old round trips keep their weights. In the study this is only roughly true: a pair traded
for the first time takes a part of the dollar from the others. -/
theorem more_trips_help_iff_they_pay {s more : Finset Trip} {w gain cost : Trip → ℝ} (new : Disjoint s more)
    (traded : 0 < ∑ i ∈ more, w i) :
    profit s w gain cost < profit (s ∪ more) w gain cost ↔ average more w cost < average more w gain := by
  rw [← pays_iff_one_trip_pays traded]
  have : profit (s ∪ more) w gain cost = profit s w gain cost + profit more w gain cost := Finset.sum_union new
  rw [this, lt_add_iff_pos_right]

/-- How many times the gain covers the costs, computed from the profit before and after costs. -/
noncomputable def cover (before after : ℝ) : ℝ := before / (before - after)

omit [DecidableEq Trip] in
/-- The average gain of a round trip can be read from the profit before and after costs: it is the average cost times `cover`. -/
theorem gain_of_one_trip {s : Finset Trip} {w gain cost : Trip → ℝ} (traded : 0 < ∑ i ∈ s, w i) (costly : 0 < average s w cost) :
    average s w gain = average s w cost * cover (profit s w gain 0) (profit s w gain cost) := by
  have free : average s w 0 = 0 := by simp [average]
  rw [cover, profit_eq traded, profit_eq traded, free]
  have : (∑ i ∈ s, w i) * (average s w gain - 0) - (∑ i ∈ s, w i) * (average s w gain - average s w cost)
      = (∑ i ∈ s, w i) * average s w cost := by ring
  rw [this]
  field_simp
  ring

/-- Cost of a round trip in percent: an assumption of the paper, entered in study.toml and not measured. -/
noncomputable def paperCost : ℝ := 0.6
-- measured: versions[Rule = … without costs][In sample]
noncomputable def beforeInSample : ℝ := 20.3349
-- measured: five_minutes.in_sample.estimate
noncomputable def afterInSample : ℝ := 7.98625
-- measured: versions[Rule = … without costs][Later]
noncomputable def beforeLater : ℝ := 9.71229
-- measured: five_minutes.after_sample.estimate
noncomputable def afterLater : ℝ := -1.3206
-- measured: futures.after_sample.estimate
noncomputable def beforeFutures : ℝ := 2.08758
-- measured: futures.after_sample.net.estimate
noncomputable def afterFutures : ℝ := -2.45189

omit [DecidableEq Trip] in
/-- **The round trip stopped paying.** Take any round trips, with any weights and any gain each, that have the profits we measured before and after
costs. If the paper's coins cost what the paper assumes, their average round trip gained 0.99% in the sample and 0.53% later. On the futures
the average gain was less than half of the average cost, whatever that cost was; the funding between longs and shorts is part of it. -/
theorem one_trip_stopped_paying {sample later futures : Finset Trip} {w gain cost : Trip → ℝ} (some_sample : 0 < ∑ i ∈ sample, w i)
    (some_later : 0 < ∑ i ∈ later, w i) (some_futures : 0 < ∑ i ∈ futures, w i)
    (price : average sample w cost = paperCost) (same_price : average later w cost = paperCost)
    (before : profit sample w gain 0 = beforeInSample) (after : profit sample w gain cost = afterInSample)
    (before' : profit later w gain 0 = beforeLater) (after' : profit later w gain cost = afterLater)
    (before'' : profit futures w gain 0 = beforeFutures) (after'' : profit futures w gain cost = afterFutures) :
    (0.98 < average sample w gain ∧ average sample w gain < 0.99) ∧ (0.52 < average later w gain ∧ average later w gain < 0.53)
      ∧ average futures w gain < average futures w cost / 2 := by
  refine ⟨?_, ?_, ?_⟩
  · rw [gain_of_one_trip some_sample (by rw [price]; norm_num [paperCost]), price, before, after]
    constructor <;> norm_num [paperCost, cover, beforeInSample, afterInSample]
  · rw [gain_of_one_trip some_later (by rw [same_price]; norm_num [paperCost]), same_price, before', after']
    constructor <;> norm_num [paperCost, cover, beforeLater, afterLater]
  · have free : average futures w 0 = 0 := by simp [average]
    rw [profit_eq some_futures, free] at before''
    rw [profit_eq some_futures] at after''
    have less : beforeFutures + afterFutures < 0 := by norm_num [beforeFutures, afterFutures]
    have : (∑ i ∈ futures, w i) * (2 * average futures w gain - average futures w cost) < 0 := by linarith
    linarith [neg_of_mul_neg_right this some_futures.le]

-- measured: waits[Minutes waited = 60][In sample]
noncomputable def hourInSample : ℝ := 0.27772
-- measured: waits[Minutes waited = 0][Later]
noncomputable def atOnceLater : ℝ := 3.65041

/-- **The last delay that pays.** `sample w` and `later w` are the average profits after costs, in percent per month, with a wait of `w` minutes. We
assume that they never rise with the wait (`falls`). For a fixed holding time `CryptoPairs.Gap.later_earns_no_more` proves this from the parts of the
gap that close; the rule of the paper has no fixed holding time, but its profit did fall over all six waits that we measured. In the sample every wait
up to an hour paid. Later a trade at exactly the price of the signal still paid, but no wait of five minutes or more did. -/
theorem the_last_delay_shrank {sample later : ℝ → ℝ} (falls : Antitone sample) (falls' : Antitone later) (hour : sample 60 = hourInSample)
    (at_once : later 0 = atOnceLater) (five : later 5 = afterLater) :
    (∀ w ≤ 60, 0 < sample w) ∧ 0 < later 0 ∧ ∀ w ≥ 5, later w < 0 := by
  refine ⟨fun w early => ?_, ?_, fun w late => ?_⟩
  · have := falls early
    rw [hour] at this
    exact lt_of_lt_of_le (by norm_num [hourInSample]) this
  · rw [at_once]; norm_num [atOnceLater]
  · have := falls' late
    rw [five] at this
    exact lt_of_le_of_lt this (by norm_num [afterLater])

/-- The hypotheses of `one_trip_stopped_paying` can hold together: three round trips, each of which stands for all those of its market and time. -/
example : ∃ (w gain cost : Fin 3 → ℝ), (0 < ∑ i ∈ {0}, w i ∧ 0 < ∑ i ∈ {1}, w i ∧ 0 < ∑ i ∈ {2}, w i)
    ∧ (average {0} w cost = paperCost ∧ average {1} w cost = paperCost)
    ∧ (profit {0} w gain 0 = beforeInSample ∧ profit {0} w gain cost = afterInSample)
    ∧ (profit {1} w gain 0 = beforeLater ∧ profit {1} w gain cost = afterLater)
    ∧ profit {2} w gain 0 = beforeFutures ∧ profit {2} w gain cost = afterFutures := by
  refine ⟨![(beforeInSample - afterInSample) / paperCost, (beforeLater - afterLater) / paperCost, beforeFutures - afterFutures],
    ![paperCost * cover beforeInSample afterInSample, paperCost * cover beforeLater afterLater, cover beforeFutures afterFutures],
    ![paperCost, paperCost, 1], ?_⟩
  norm_num [profit, average, paperCost, cover, beforeInSample, afterInSample, beforeLater, afterLater, beforeFutures, afterFutures]

end CryptoPairsOutcome
