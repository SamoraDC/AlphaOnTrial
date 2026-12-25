module

public import Common

/-!
# McLean and Pontiff (2016) after their sample: why the fall may stop above zero

Traders who read about a signal compete for it, but none of them trades when the return is below their own cost. If they are equal, if each
of them moves the price in proportion to their trade and if the market has come to rest, more of them leave less, and the return falls to
their cost and not to zero. What is left then says something about those who trade: their cost, or how few they are. The data do not test
the assumptions. A return that is pay for risk, or one that is still falling, says nothing about costs.
-/

@[expose] public section

open Common

namespace PublicationDecayOutcome

/-- **Competition stops at the cost.** The original return `gap` was at least the cost of trading it. Then more equal competitors leave
less, but never less than their cost, and with ever more of them the return falls to this cost. -/
theorem what_is_left_covers_the_cost {gap cost impact : ℝ} (pays : cost ≤ gap) (positive : 0 < impact) :
    Antitone (gapLeft gap cost impact) ∧ (∀ n, cost ≤ gapLeft gap cost impact n)
      ∧ Filter.Tendsto (gapLeft gap cost impact) Filter.atTop (nhds cost) := by
  have room : 0 ≤ gap - cost := sub_nonneg.2 pays
  refine ⟨fun n m more => ?_, fun n => ?_, competition_leaves_the_cost gap cost impact positive⟩
  · rw [gap_left _ _ _ _ positive, gap_left _ _ _ _ positive]
    have : (n : ℝ) ≤ m := Nat.cast_le.2 more
    gcongr
  · rw [gap_left _ _ _ _ positive]
    exact le_add_of_nonneg_right (div_nonneg room (by positivity))

/-- The part of the original return that is left: the part that the cost takes, and of the remainder one part in `n + 1`. -/
theorem share_left {gap cost impact : ℝ} (n : ℕ) (some : 0 < gap) (positive : 0 < impact) :
    gapLeft gap cost impact n / gap = cost / gap + (1 - cost / gap) / (n + 1) := by
  rw [gap_left _ _ _ _ positive]
  field_simp

/-- **Why one return keeps more of itself than another.** Let `b` have been worth its cost. If a larger part is left of `a` than of `b`, then
trading takes a larger part of the original return of `a`, or fewer traders compete for it. With equally many traders (at least one) the
cost alone decides. -/
theorem more_is_left_where_dearer_or_less_crowded {gapA costA impactA gapB costB impactB : ℝ} {n m : ℕ} (someA : 0 < gapA) (someB : 0 < gapB)
    (positiveA : 0 < impactA) (positiveB : 0 < impactB) (paysB : costB ≤ gapB) :
    (gapLeft gapB costB impactB m / gapB < gapLeft gapA costA impactA n / gapA → costB / gapB < costA / gapA ∨ n < m)
      ∧ (n = m → 1 ≤ n → (gapLeft gapB costB impactB m / gapB < gapLeft gapA costA impactA n / gapA ↔ costB / gapB < costA / gapA)) := by
  rw [share_left n someA positiveA, share_left m someB positiveB]
  have partB : costB / gapB ≤ 1 := (div_le_one someB).2 paysB
  generalize costA / gapA = a at *
  generalize costB / gapB = b at *
  have shape : ∀ (k : ℕ) (x : ℝ), x + (1 - x) / (k + 1) = (x * k + 1) / (k + 1) := fun k x => by field_simp; ring
  constructor
  · intro larger
    by_contra none
    rw [not_or, not_lt, not_lt] at none
    have cheaper : a + (1 - a) / (n + 1) ≤ b + (1 - b) / (n + 1) := by
      rw [shape, shape]
      gcongr
      exact none.1
    have crowded : b + (1 - b) / ((n : ℝ) + 1) ≤ b + (1 - b) / (m + 1) := by
      have : (m : ℝ) ≤ n := Nat.cast_le.2 none.2
      have : 0 ≤ 1 - b := sub_nonneg.2 partB
      gcongr
    linarith
  · rintro rfl one
    have : (0 : ℝ) < n := Nat.cast_pos.2 one
    rw [shape, shape, div_lt_div_iff_of_pos_right (by positivity), add_lt_add_iff_right, mul_lt_mul_iff_left₀ this]

-- measured: sides[Months = After publication][Long minus short %]
/-- Average return of the published signals after publication, percent per month. -/
noncomputable def left : ℝ := 0.307982
-- measured: sides[Months = After publication][Long side %]
/-- The part of it that comes from the stocks bought. -/
noncomputable def leftLong : ℝ := 0.100364
-- measured: sides[Months = After publication][Short side %]
/-- The part of it that comes from the stocks sold short. -/
noncomputable def leftShort : ℝ := 0.207618
-- measured: sides[Months = In sample][Long side %]
/-- What the stocks bought earned in the samples of the papers. -/
noncomputable def sampleLong : ℝ := 0.299714
-- measured: sides[Months = In sample][Short side %]
/-- What the stocks sold short earned in the samples of the papers. -/
noncomputable def sampleShort : ℝ := 0.38612

/-- **The most that trading can cost.** If the average after publication is what such a competition has left, for a return that was once
worth its cost, then trading one of these signals costs the competitors at most 0.31% a month. -/
theorem their_cost_is_at_most {gap cost impact : ℝ} {n : ℕ} (pays : cost ≤ gap) (positive : 0 < impact)
    (rest : gapLeft gap cost impact n = left) : cost ≤ 0.307982 := by
  have := (what_is_left_covers_the_cost pays positive).2.1 n
  rw [rest] at this
  simpa [left] using this

/-- Both returns that are left in the next theorem are possible: all of the in-sample return was real, two traders act on each side, and
trading costs 0.118% on the short side and 0.0007% on the long side. -/
example : gapLeft (1 * sampleShort) 0.118367 1 2 = leftShort ∧ gapLeft (1 * sampleLong) 0.000689 1 2 = leftLong := by
  rw [gap_left _ _ _ _ one_pos, gap_left _ _ _ _ one_pos]
  norm_num [sampleShort, leftShort, sampleLong, leftLong]

/-- **The short side costs more to trade or is less crowded.** 54% of the in-sample return is left on the short side and 33% on the long side. If both
are at rest after such a competition, and the same part `real` of both in-sample returns was more than luck, then trading takes a larger
part of the original return on the short side, or fewer traders compete there. If equally many compete on both sides, it is the cost.
The theorem takes the two shares as exact. In the data the gap between them is smaller than its standard error, so it may be chance. -/
theorem short_side_is_dearer_or_less_crowded {real costShort impactShort costLong impactLong : ℝ} {n m : ℕ} (some : 0 < real)
    (positiveShort : 0 < impactShort) (positiveLong : 0 < impactLong) (pays : costLong ≤ real * sampleLong)
    (restShort : gapLeft (real * sampleShort) costShort impactShort n = leftShort)
    (restLong : gapLeft (real * sampleLong) costLong impactLong m = leftLong) :
    (costLong / (real * sampleLong) < costShort / (real * sampleShort) ∨ n < m)
      ∧ (n = m → 1 ≤ n → costLong / (real * sampleLong) < costShort / (real * sampleShort)) := by
  have short : 0 < real * sampleShort := mul_pos some (by norm_num [sampleShort])
  have long : 0 < real * sampleLong := mul_pos some (by norm_num [sampleLong])
  have larger : leftLong / (real * sampleLong) < leftShort / (real * sampleShort) := by
    rw [div_lt_div_iff₀ long short]
    have : leftLong * sampleShort < leftShort * sampleLong := by norm_num [leftLong, leftShort, sampleLong, sampleShort]
    nlinarith
  have general := more_is_left_where_dearer_or_less_crowded (n := n) (m := m) (costA := costShort) short long positiveShort positiveLong pays
  rw [restShort, restLong] at general
  exact ⟨general.1 larger, fun same one => (general.2 same one).1 larger⟩

end PublicationDecayOutcome
