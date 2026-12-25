module

public import Common
public import Mathlib.Algebra.Order.BigOperators.Group.Finset
public import Mathlib.Data.Fintype.BigOperators
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.FinCases

/-!
# Chen, Chen, Hsin and Lee (2014) after the sample: a mix cannot earn what none of its parts earns

Three strategies are held side by side. The gain of the mix is the average of the gains of its parts, and so is its cost, less what is
saved where one part buys what another sells. Mixing makes the result steadier; it does not lift it above the best part. The numbers are averages of
the past. They are known only roughly, and the theorem about them says nothing about that error.
-/

@[expose] public section

open Finset

namespace TripleMomentumOutcome

variable {Signal : Type*} [Fintype Signal]

/-- Average over the signals, with the share of the capital that each of them gets. -/
def mix (share x : Signal → ℝ) : ℝ := ∑ s, share s * x s

/-- What is left of the mix when the part `saved` of the trading costs falls away: trades that cancel, patience, cheaper markets. -/
def net (share gain cost : Signal → ℝ) (saved : ℝ) : ℝ := mix share gain - (1 - saved) * mix share cost

/-- **A mix pays exactly when it saves enough of its costs**: more than the part that its average gain does not cover. With nothing saved,
its average gain must exceed its average cost. -/
theorem pays_iff_enough_is_saved (share gain cost : Signal → ℝ) {saved : ℝ} (costly : 0 < mix share cost) :
    0 < net share gain cost saved ↔ 1 - mix share gain / mix share cost < saved := by
  have key : 1 - mix share gain / mix share cost < saved ↔ 1 - saved < mix share gain / mix share cost := by
    constructor <;> intro h <;> linarith
  rw [key, lt_div_iff₀ costly, net, sub_pos]

/-- **No mix rescues parts that do not cover their costs.** The shares are not negative and add up to one, but may be chosen with hindsight. -/
theorem no_mix_pays {share gain cost : Signal → ℝ} (long : ∀ s, 0 ≤ share s) (whole : ∑ s, share s = 1)
    (short_of_cost : ∀ s, gain s < cost s) : net share gain cost 0 < 0 := by
  have some : ∃ s ∈ univ, 0 < share s := exists_lt_of_sum_lt (s := univ) (f := fun _ => (0 : ℝ)) (by simp [whole])
  obtain ⟨s, -, hs⟩ := some
  have : mix share gain < mix share cost :=
    sum_lt_sum (fun i _ => mul_le_mul_of_nonneg_left (short_of_cost i).le (long i)) ⟨s, mem_univ s, mul_lt_mul_of_pos_left (short_of_cost s) hs⟩
  simp only [net]; linarith

/-- **One more signal lowers the average exactly when it earns less than the signals that are there already.** `n` signals in equal parts earn
`before`, the new one earns `new`; both before costs or both after them. -/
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

/-- **The version by size.** At these averages and the historical costs it lost what the results say, no other division of the capital would have
paid, and equal parts would have paid only if about two thirds of the costs had fallen away. -/
theorem the_version_by_size :
    |net equalParts later historicalCost 0 - afterCosts| < 0.00001 ∧
      (∀ share : Fin 3 → ℝ, (∀ s, 0 ≤ share s) → ∑ s, share s = 1 → net share later historicalCost 0 < 0) ∧
      (net equalParts later historicalCost 0.66 < 0 ∧ 0 < net equalParts later historicalCost 0.67) := by
  refine ⟨?_, fun share long whole => no_mix_pays long whole fun s => ?_, ?_, ?_⟩
  · rw [abs_lt]; constructor <;> norm_num [net, mix, Fin.sum_univ_three, equalParts, later, historicalCost, revenue, earnings, price, afterCosts]
  · fin_cases s <;> norm_num [later, historicalCost, revenue, earnings, price]
  · norm_num [net, mix, Fin.sum_univ_three, equalParts, later, historicalCost, revenue, earnings, price]
  · norm_num [net, mix, Fin.sum_univ_three, equalParts, later, historicalCost, revenue, earnings, price]

end TripleMomentumOutcome
