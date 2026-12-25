module

public import Common
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Data.Fintype.BigOperators
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.FinCases

/-!
# Chen, Chen, Hsin and Lee (2014) after the sample: a mix cannot earn what none of its parts earns

Three strategies are held side by side. The gain of the mix is the average of the gains of its parts, and so is its cost, less what is saved where one
part buys what another sells. So a mix can pay only if one of its parts would pay with the same share of its costs saved. The numbers are averages of
the past. They are known only roughly, and the theorem about them says nothing about that error.
-/

@[expose] public section

open Finset

namespace TripleMomentumOutcome

variable {Signal : Type*} [Fintype Signal]

/-- Average over the signals, with the share of the capital that each of them gets. -/
def mix (share x : Signal → ℝ) : ℝ := ∑ s, share s * x s

/-- What the mix pays for trading if nothing is saved. A strategy held the wrong way round, with a negative share, costs as much. -/
def bill (share cost : Signal → ℝ) : ℝ := mix (fun s => |share s|) cost

/-- What is left of the mix when the part `saved` of the whole bill falls away: trades that cancel, patience, cheaper markets. -/
def net (share gain cost : Signal → ℝ) (saved : ℝ) : ℝ := mix share gain - (1 - saved) * bill share cost

/-- **A mix pays exactly when it saves enough of its costs**: more than the part that its average gain does not cover. With nothing saved,
its average gain must exceed its average cost. -/
theorem pays_iff_enough_is_saved (share gain cost : Signal → ℝ) {saved : ℝ} (costly : 0 < bill share cost) :
    0 < net share gain cost saved ↔ 1 - mix share gain / bill share cost < saved := by
  have key : 1 - mix share gain / bill share cost < saved ↔ 1 - saved < mix share gain / bill share cost := by
    constructor <;> intro h <;> linarith
  rw [key, lt_div_iff₀ costly, net, sub_pos]

/-- **A mix can pay exactly when one part can pay alone**, held the right way round. `saved` is the part of the bill that falls away, the same for the mix
and for the part. The shares may be chosen with hindsight and may be negative, and they need not add up to one. So mixing itself makes
no profit: a mix of parts that do not cover their costs pays only if it saves more of its bill than would make the best part pay. -/
theorem a_mix_pays_iff_a_part_pays (gain cost : Signal → ℝ) (saved : ℝ) :
    (∃ share, 0 < net share gain cost saved) ↔ ∃ s, (1 - saved) * cost s < |gain s| := by
  classical
  constructor
  · rintro ⟨share, pays⟩
    by_contra! none
    have : mix share gain ≤ (1 - saved) * bill share cost := by
      rw [bill, mix, mix, mul_sum]
      refine sum_le_sum fun s _ => ?_
      calc share s * gain s ≤ |share s| * |gain s| := by rw [← abs_mul]; exact le_abs_self _
        _ ≤ |share s| * ((1 - saved) * cost s) := mul_le_mul_of_nonneg_left (none s) (abs_nonneg _)
        _ = (1 - saved) * (|share s| * cost s) := by ring
    unfold net at pays
    linarith
  · rintro ⟨s, pays⟩
    have alone (c : ℝ) : net (Pi.single s c) gain cost saved = c * gain s - (1 - saved) * (|c| * cost s) := by
      simp [net, bill, mix, Pi.single_apply, apply_ite abs, ite_mul]
    rcases abs_cases (gain s) with ⟨h, -⟩ | ⟨h, -⟩
    · exact ⟨Pi.single s 1, by rw [alone, abs_one]; linarith⟩
    · exact ⟨Pi.single s (-1), by rw [alone, abs_neg, abs_one]; linarith⟩

/-- **One more signal lowers the average exactly when it earns less than the average of the signals that are there already.** `n` signals in equal
parts earn `before`, the new one earns `new`; both before costs or both after them. -/
theorem one_more_signal_lowers_iff {n before new : ℝ} (some : 0 < n) : (n * before + new) / (n + 1) < before ↔ new < before := by
  rw [div_lt_iff₀ (by linarith)]
  constructor <;> intro h <;> linarith

-- measured: versions[Stocks = fifths, weighted by size][Later: Revenue %]
noncomputable def revenue : ℝ := 0.144421
-- measured: versions[Stocks = fifths, weighted by size][Later: Earnings %]
noncomputable def earnings : ℝ := 0.0854105
-- measured: versions[Stocks = fifths, weighted by size][Later: Price %]
noncomputable def price : ℝ := 0.294263
-- measured: by_size.after_sample.net.estimate
/-- What the version by size earned after costs, percent per month. -/
noncomputable def afterCosts : ℝ := -0.348635

/-- Later gains of the three strategies with stocks weighted by size, percent per month. -/
noncomputable def later : Fin 3 → ℝ := ![revenue, earnings, price]
/-- The costs of the design, from Novy-Marx and Velikov (2016), Table 3. They are averages up to 2013 and are not measured here. -/
noncomputable def historicalCost : Fin 3 → ℝ := ![0.46, 0.46, 0.65]
/-- A third of the capital in each. -/
noncomputable def equalParts : Fin 3 → ℝ := fun _ => 1 / 3

/-- **The version by size.** At these averages and the historical costs it lost as much as the results say. No division of the capital would have
paid, not even with parts held the wrong way round, unless more than 54.7% of the bill had fallen away; at 54.8% the price strategy alone just pays.
Equal parts would have needed about two thirds. -/
theorem the_version_by_size :
    |net equalParts later historicalCost 0 - afterCosts| < 0.00001 ∧
      (∀ saved ≤ 0.547, ∀ share, net share later historicalCost saved ≤ 0) ∧
      0 < net ![0, 0, 1] later historicalCost 0.548 ∧
      (net equalParts later historicalCost 0.66 < 0 ∧ 0 < net equalParts later historicalCost 0.67) := by
  have third : |(1 : ℝ) / 3| = 1 / 3 := abs_of_pos (by norm_num)
  refine ⟨?_, fun saved little share => ?_, ?_, ?_, ?_⟩
  · rw [abs_lt]
    constructor <;> norm_num [net, bill, mix, Fin.sum_univ_three, equalParts, later, historicalCost, revenue, earnings, price, afterCosts, third]
  · by_contra! pays
    obtain ⟨s, h⟩ := (a_mix_pays_iff_a_part_pays later historicalCost saved).1 ⟨share, pays⟩
    fin_cases s <;> norm_num [later, historicalCost, revenue, earnings, price, abs_of_pos] at h <;> linarith
  · norm_num [net, bill, mix, Fin.sum_univ_three, later, historicalCost, revenue, earnings, price]
  · norm_num [net, bill, mix, Fin.sum_univ_three, equalParts, later, historicalCost, revenue, earnings, price, third]
  · norm_num [net, bill, mix, Fin.sum_univ_three, equalParts, later, historicalCost, revenue, earnings, price, third]

end TripleMomentumOutcome
