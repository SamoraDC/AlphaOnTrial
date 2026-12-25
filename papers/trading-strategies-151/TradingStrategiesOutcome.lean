module

public import Common
public import Mathlib.MeasureTheory.Measure.Lebesgue.Basic

/-!
# Kakushadze and Serur (2018) after 2020: a catalogue is a lottery with many tickets, and every trade must earn its cost

Two conditions decide what the later years can say. The first is about the reader of a catalogue, who sees the best of many rules: one of them can
look good by luck alone, unless its p-value is small enough for the number of rules that were tried. The second is about each rule: what it earns per
dollar traded must exceed what a dollar traded costs.
-/

@[expose] public section

open MeasureTheory

namespace TradingStrategiesOutcome

/-- **The best of many.** None of the rules is worth anything: for every `a`, the p-value of each is at most `a` with a chance of at most `a`.
Then the chance that at least one of them is at most `a` is at most their number times `a`. Nothing is assumed about how the rules
move together. -/
theorem luck_of_the_best {Ω ι : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] [Fintype ι] (p : ι → Ω → ℝ)
    (worthless : ∀ i a, 0 ≤ a → μ.real {ω | p i ω ≤ a} ≤ a) {a : ℝ} (ha : 0 ≤ a) :
    μ.real {ω | ∃ i, p i ω ≤ a} ≤ Fintype.card ι * a := by
  have all : {ω | ∃ i, p i ω ≤ a} = ⋃ i, {ω | p i ω ≤ a} := by ext; simp
  rw [all]
  calc μ.real (⋃ i, {ω | p i ω ≤ a}) ≤ ∑ i, μ.real {ω | p i ω ≤ a} := measureReal_iUnion_fintype_le _
    _ ≤ ∑ _i : ι, a := Finset.sum_le_sum fun i _ => worthless i a ha
    _ = Fintype.card ι * a := by simp

/-- So a limit of `level / n` for the p-value of each of `n` rules keeps the chance of any false alarm at or below `level`. -/
theorem one_bar_for_all {Ω ι : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] [Fintype ι] [Nonempty ι] (p : ι → Ω → ℝ)
    (worthless : ∀ i a, 0 ≤ a → μ.real {ω | p i ω ≤ a} ≤ a) {level : ℝ} (positive : 0 ≤ level) :
    μ.real {ω | ∃ i, p i ω ≤ level / Fintype.card ι} ≤ level := by
  have some_rules : (Fintype.card ι : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  simpa [mul_div_cancel₀ level some_rules] using luck_of_the_best p worthless (a := level / Fintype.card ι) (by positivity)

/-- The hypothesis can be met: a number drawn evenly between 0 and 1 is such a p-value. -/
example (a : ℝ) (ha : 0 ≤ a) : (volume.restrict (Set.Icc (0 : ℝ) 1)).real {x | x ≤ a} ≤ a := by
  rw [measureReal_restrict_apply (show MeasurableSet {x : ℝ | x ≤ a} from measurableSet_Iic)]
  calc volume.real ({x : ℝ | x ≤ a} ∩ Set.Icc 0 1) ≤ volume.real (Set.Icc (0 : ℝ) a) :=
        measureReal_mono (fun x hx => ⟨hx.2.1, hx.1⟩) (by simp)
    _ = a := by simp [ha]

/-- Rules in the catalogue that were tried, each of them once. -/
def tried : ℝ := 32
-- measured: rules[Rule = Momentum with a moving average as filter][p after costs]
/-- The p-value of the best of them after costs: the chance that a worthless rule looks at least as good. -/
noncomputable def best : ℝ := 0.0132331
-- measured: rules[Rule = Reversal of the day, optimised][p after costs]
/-- The same number for the worst; one minus it is the chance that a worthless rule looks at least as bad. -/
noncomputable def worst : ℝ := 0.99992
-- measured: rules[Rule = Reversal of the day, free of market and size][p after costs]
noncomputable def nextWorst : ℝ := 0.99967

/-- The best rule misses the limit for 32 rules: among so many worthless rules the upper limit for the chance of such luck is 42%, not 5%. The two
worst rules pass the same limit on the losing side, even when both sides of all rules count as tries. -/
theorem no_winner_but_two_losers :
    0.05 / tried < best ∧ 0.42 < tried * best ∧ 1 - worst < 0.05 / (2 * tried) ∧ 1 - nextWorst < 0.05 / (2 * tried) := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> norm_num [tried, best, worst, nextWorst]

/-- What is left of `gained` when `traded` dollars were bought or sold and each of them cost `cost`. -/
def left (gained traded cost : ℝ) : ℝ := gained - traded * cost

/-- A rule pays exactly when it earns more per dollar traded than a dollar traded costs. -/
theorem pays_iff {gained traded cost : ℝ} (trades : 0 < traded) : 0 < left gained traded cost ↔ cost < gained / traded := by
  rw [lt_div_iff₀ trades, left]
  constructor <;> intro h <;> linarith

-- measured: mixes[Mix = reversal][Before costs %]
/-- Percent of the capital per year that the reversal rules earned together before costs. -/
noncomputable def reversalGain : ℝ := 3.70133
-- measured: mixes[Mix = reversal][After costs %]
noncomputable def reversalKept : ℝ := -32.3534
-- measured: mixes[Mix = reversal][Traded per day]
/-- Times the capital that they bought and sold per day. -/
noncomputable def reversalTraded : ℝ := 1.32243
-- measured: mixes[Mix = momentum][Before costs %]
noncomputable def momentumGain : ℝ := 49.0191
-- measured: mixes[Mix = momentum][After costs %]
noncomputable def momentumKept : ℝ := 45.5956
-- measured: mixes[Mix = momentum][Traded per day]
noncomputable def momentumTraded : ℝ := 0.12001

/-- Cost of a traded dollar in percent: what trading took in a year over what was traded in a year. -/
noncomputable def costOf (gained kept traded : ℝ) : ℝ := (gained - kept) / (365 * traded)

/-- Both families paid between 0.07 and 0.08 cents per dollar traded. Before costs, reversal earned less than 0.01 cents per dollar traded and
momentum more than one cent, so they stand on the two sides of the condition. -/
theorem same_cost_two_sides :
    (0.07 < costOf reversalGain reversalKept reversalTraded ∧ costOf reversalGain reversalKept reversalTraded < 0.08) ∧
    (0.07 < costOf momentumGain momentumKept momentumTraded ∧ costOf momentumGain momentumKept momentumTraded < 0.08) ∧
    reversalGain / (365 * reversalTraded) < 0.01 ∧ 1 < momentumGain / (365 * momentumTraded) := by
  refine ⟨⟨?_, ?_⟩, ⟨?_, ?_⟩, ?_, ?_⟩ <;>
    norm_num [costOf, reversalGain, reversalKept, reversalTraded, momentumGain, momentumKept, momentumTraded]

end TradingStrategiesOutcome
