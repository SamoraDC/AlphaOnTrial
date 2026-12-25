module

public import Common

/-!
# De Bondt and Thaler (1985) after the sample: one good month against eleven

What is left of the bet comes in January. Two questions decide what that is worth. Does one month pay for the rest of the
year and for the trades? And why does somebody sell a loser in December, just before it recovers?

The second answer follows the example of Kang, Pekkala, Polk and Ribeiro (2011, p. 2): a loss sold in December cuts this
year's tax, a loss sold in January cuts the tax of the year after.
-/

@[expose] public section

namespace LongTermReversalOutcome

/-! ### Does January pay for the year? -/

/-- What a bet held all year earns: `gain k` in month `k`, with January as month 0, less the same cost every month. -/
def year (gain : Fin 12 → ℝ) (cost : ℝ) : ℝ := ∑ k, (gain k - cost)

/-- The bet pays exactly when January earns more than the other eleven months lose and the trades of the year cost. -/
theorem pays_iff_january_covers_the_year (gain : Fin 12 → ℝ) (cost : ℝ) :
    0 < year gain cost ↔ -(∑ k : Fin 11, gain k.succ) + 12 * cost < gain 0 := by
  have split : year gain cost = gain 0 + ∑ k : Fin 11, gain k.succ - 12 * cost := by
    rw [year, Finset.sum_sub_distrib, Fin.sum_univ_succ]
    simp
  rw [split]
  constructor <;> intro h <;> linarith

-- measured: constructions[Sort = … weighted by size][Later, January %]
/-- Losers minus winners weighted by size in an average January since 1981, in percent. -/
noncomputable def january : ℝ := 2.03289
-- measured: constructions[Sort = … weighted by size][Later, other months %]
/-- The same in an average month from February to December. -/
noncomputable def otherMonth : ℝ := -0.14901
-- measured: costs[Months = Later][Cost %]
/-- Cost per month of a similar sort, on three years of returns, 1981 to 2017. -/
noncomputable def measuredCost : ℝ := 0.132122

/-- The average year since 1981. -/
noncomputable def laterYear : Fin 12 → ℝ := fun k => if k = 0 then january else otherMonth

/-- Weighted by size, January still pays for the other eleven months, but only if trading costs less than 0.033% a month.
The measured cost is four times as much. -/
theorem january_does_not_pay_the_trades :
    0 < year laterYear 0 ∧ year laterYear measuredCost < 0 ∧ ∀ cost, 0 < year laterYear cost → cost < 0.033 := by
  have total (cost : ℝ) : year laterYear cost = january + 11 * otherMonth - 12 * cost := by
    rw [year, Finset.sum_sub_distrib, Fin.sum_univ_succ]
    simp [laterYear, Fin.succ_ne_zero]
  refine ⟨?_, ?_, fun cost pays => ?_⟩
  · rw [total]; norm_num [january, otherMonth]
  · rw [total]; norm_num [january, otherMonth, measuredCost]
  · rw [total] at pays; norm_num [january, otherMonth] at pays; linarith

/-! ### Why would anybody sell in December? -/

/-- Money from selling now at `price` a share that was bought at `paid`: the price and the tax saved this year. -/
def sellInDecember (tax paid price : ℝ) : ℝ := price + tax * (paid - price)

/-- Money from selling after a rise by the share `rebound`. The tax is saved a year later, so it is divided by `1 + interest`. -/
noncomputable def sellInJanuary (tax interest rebound paid price : ℝ) : ℝ :=
  price * (1 + rebound) + tax * (paid - price * (1 + rebound)) / (1 + interest)

/-- Selling before the rise is no mistake exactly when a year of interest on the tax saved is worth at least the rise after
tax. Without
interest it is never worth it, however large the loss. -/
theorem december_is_no_mistake_iff {tax interest rebound paid price : ℝ} (nonneg : 0 ≤ interest) :
    sellInJanuary tax interest rebound paid price ≤ sellInDecember tax paid price
      ↔ price * rebound * (1 + interest - tax) ≤ tax * interest * (paid - price) := by
  have positive : 0 < 1 + interest := by linarith
  have gap : sellInDecember tax paid price - sellInJanuary tax interest rebound paid price
      = (tax * interest * (paid - price) - price * rebound * (1 + interest - tax)) / (1 + interest) := by
    unfold sellInDecember sellInJanuary
    field_simp
    ring
  rw [← sub_nonneg, gap, le_div_iff₀ positive, zero_mul, sub_nonneg]

-- measured: january_losers.after_sample.estimate
/-- What losers earned beyond the average stock in an average January since 1981, in percent. -/
noncomputable def januaryOfLosers : ℝ := 5.05576

/-- With the tax rate of 30% of the article's example and interest of at most its 5%, the tax pays for giving up the measured
January only if the share has lost more than 71% of what was paid for it. -/
theorem only_after_a_fall_of_71_percent {interest paid price : ℝ} (nonneg : 0 ≤ interest) (low : interest ≤ 0.05)
    (positive : 0 < price)
    (sells : sellInJanuary 0.3 interest (januaryOfLosers / 100) paid price ≤ sellInDecember 0.3 paid price) :
    price < 0.29 * paid := by
  rw [december_is_no_mistake_iff nonneg] at sells
  by_contra high
  push Not at high
  norm_num [januaryOfLosers] at sells
  nlinarith [mul_nonneg nonneg (sub_nonneg.2 high), mul_nonneg positive.le (sub_nonneg.2 low)]

/-- The condition can be met: bought at 100, worth 20, five percent interest. -/
example : sellInJanuary 0.3 0.05 (januaryOfLosers / 100) 100 20 ≤ sellInDecember 0.3 100 20 := by
  norm_num [sellInJanuary, sellInDecember, januaryOfLosers]

end LongTermReversalOutcome
