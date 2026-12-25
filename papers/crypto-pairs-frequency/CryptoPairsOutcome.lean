module

public import Common

/-!
# Fil and Kristoufek (2020) after the sample: trading more often cannot rescue a pair

The paper finds that the same rule earns more the more often one looks. A round trip opens a pair and closes it again, which takes four
trades. The theorems say what decides: whether the average round trip gains more than it costs. The number of round trips only makes the gain
or the loss larger. The last theorem puts the measured averages on their side of this condition.

The averages have an error, so the numbers describe these years and are no law. In the study a dollar is spread over the pairs that were
traded in a period; this is why every round trip has a weight.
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

/-- **Looking more often helps only if the added round trips pay for themselves.** Otherwise they leave the profit as it is or lower it. -/
theorem more_trips_help_iff_they_pay {s more : Finset Trip} {w gain cost : Trip → ℝ} (new : Disjoint s more)
    (traded : 0 < ∑ i ∈ more, w i) :
    profit s w gain cost < profit (s ∪ more) w gain cost ↔ average more w cost < average more w gain := by
  rw [← pays_iff_one_trip_pays traded]
  have : profit (s ∪ more) w gain cost = profit s w gain cost + profit more w gain cost := Finset.sum_union new
  rw [this, lt_add_iff_pos_right]

/-- How many times the costs were earned, from the profit before and after them. -/
noncomputable def cover (before after : ℝ) : ℝ := before / (before - after)

omit [DecidableEq Trip] in
/-- The gain of one round trip can be read from the profit before and after costs: it is the average cost times `cover`. -/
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

/-- A round trip of the paper's coins gained 0.99% in the sample and 0.53% later, and cost 0.6%. On the futures it earned less than
half of what it cost. -/
theorem one_trip_stopped_paying :
    0.98 < paperCost * cover beforeInSample afterInSample ∧ paperCost * cover beforeInSample afterInSample < 0.99
      ∧ 0.52 < paperCost * cover beforeLater afterLater ∧ paperCost * cover beforeLater afterLater < 0.53
      ∧ 0.45 < cover beforeFutures afterFutures ∧ cover beforeFutures afterFutures < 0.46 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    norm_num [paperCost, cover, beforeInSample, afterInSample, beforeLater, afterLater, beforeFutures, afterFutures]

/-- The hypotheses can hold together: one round trip that gains three and costs one. -/
example : 0 < profit {0} (fun _ : ℕ => 1) (fun _ => 3) (fun _ => 1) := by norm_num [profit]

end CryptoPairsOutcome
