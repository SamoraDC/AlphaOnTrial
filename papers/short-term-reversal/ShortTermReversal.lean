module

public import Common
public import Mathlib.MeasureTheory.Function.L2Space
public import Mathlib.Probability.Distributions.Uniform

/-!
# Jegadeesh (1990): is the reversal of monthly returns real, or is it the bid-ask spread?

The paper measures reversal by the covariance, across stocks, of the returns of two consecutive months
(Section I.A). Prices are recorded at the bid or at the ask, and the end of the first month is also the start of
the second, so one recorded price enters both returns with opposite signs. This alone looks like a reversal
(footnote 21). The paper therefore measures the first month again without its last day (Section III.C).

* `recorded_profit`: the average profit of buying losers and selling winners has exactly three parts.
* `profit_without_last_day`, `profit_without_last_day_has_two_sources`: without the last day the spread is gone. An average
  profit that is still there comes from true prices, but in two ways: a stock comes back itself, or others follow it later.
* `followers_look_like_reversal`: a market in which no stock comes back and the profit is still there.
* `traded_profit`, `spread_is_not_a_profit`: what is left for somebody who pays the spread or a part of it.
* `spread_looks_like_reversal`: a market in which nothing can be predicted and the reversal still appears.

Real markets break two assumptions. The side of the last trade is taken as independent of the news (`side_news`), but sellers
often know something, which is adverse selection. And it is taken as independent of the sides of the other stocks (`side_side`), but
after a fall of the whole market most last trades are at the bid. A stock that does not trade every day breaks it too: the same last trade
then sets the price at two moments.
-/

@[expose] public section

open MeasureTheory Finset

namespace ShortTermReversal

variable {Ω Stock : Type*} [MeasurableSpace Ω] [Fintype Stock]

/-- Average over all stocks. -/
noncomputable def average (x : Stock → ℝ) : ℝ := (∑ i, x i) / Fintype.card Stock

/-- Covariance across stocks, `cov_i` in the paper. -/
noncomputable def across (x y : Stock → ℝ) : ℝ := average fun i => (x i - average x) * (y i - average y)

/-- The moments at which prices are recorded: the start of the first month, the day before its end, its end,
which is the start of the second month, and the end of the second month. -/
inductive Moment
  | start | dayBefore | turn | finish
  deriving DecidableEq, Fintype

/-- The time between two such moments: the first month without its last day, that day, the second month. -/
inductive Stretch
  | early | lastDay | second
  deriving DecidableEq, Fintype

/-- Two consecutive months of a stock market. Prices and returns are in logarithms. -/
structure Market (P : Measure Ω) (Stock : Type*) [Fintype Stock] where
  /-- Expected return per month. -/
  mean : Stock → ℝ
  /-- The part of a month's expected return that is earned before its last day. -/
  share : ℝ
  /-- Bid-ask spread as a part of the price. -/
  spread : Stock → ℝ
  /-- Unexpected change of the true price. -/
  news : Stretch → Stock → Ω → ℝ
  /-- The last trade before a moment was at the ask, `1`, or at the bid, `-1`. -/
  side : Moment → Stock → Ω → ℝ
  share_nonneg : 0 ≤ share
  spread_nonneg : ∀ i, 0 ≤ spread i
  news_mem : ∀ s i, MemLp (news s i) 2 P
  news_mean : ∀ s i, ∫ ω, news s i ω ∂P = 0
  side_measurable : ∀ t i, AEStronglyMeasurable (side t i) P
  side_values : ∀ t i ω, side t i ω = 1 ∨ side t i ω = -1
  /-- Bid and ask are equally likely: with the next two, the assumptions of Roll (1984). -/
  side_mean : ∀ t i, ∫ ω, side t i ω ∂P = 0
  /-- The side of a trade says nothing about the news. Informed traders break this in real markets. -/
  side_news : ∀ t i s j, ∫ ω, side t i ω * news s j ω ∂P = 0
  /-- Nor about the side of another trade. When all stocks fall together, real markets break this. -/
  side_side : ∀ t i u j, (t, i) ≠ (u, j) → ∫ ω, side t i ω * side u j ω ∂P = 0

namespace Market

variable {P : Measure Ω} (M : Market P Stock)

/-- The true price, counted from the start of the first month. -/
def truePrice : Moment → Stock → Ω → ℝ
  | .start, _, _ => 0
  | .dayBefore, i, ω => M.share * M.mean i + M.news .early i ω
  | .turn, i, ω => M.mean i + (M.news .early i ω + M.news .lastDay i ω)
  | .finish, i, ω => M.mean i + (M.news .early i ω + M.news .lastDay i ω) + (M.mean i + M.news .second i ω)

/-- The recorded price: the true one plus half the spread at the ask, or minus half the spread at the bid. -/
noncomputable def recorded (t : Moment) (i : Stock) (ω : Ω) : ℝ := M.truePrice t i ω + M.spread i / 2 * M.side t i ω

/-- Recorded return of the first month. -/
noncomputable def oldReturn (i : Stock) (ω : Ω) : ℝ := M.recorded .turn i ω - M.recorded .start i ω

/-- Recorded return of the first month without its last day. -/
noncomputable def shortReturn (i : Stock) (ω : Ω) : ℝ := M.recorded .dayBefore i ω - M.recorded .start i ω

/-- Recorded return of the second month. It starts from the price at which the first month ends. -/
noncomputable def newReturn (i : Stock) (ω : Ω) : ℝ := M.recorded .finish i ω - M.recorded .turn i ω

/-- What the strategy holds of a stock: the more, the further its past return fell short of the average. -/
noncomputable def holding (past : Stock → Ω → ℝ) (i : Stock) (ω : Ω) : ℝ := average (fun j => past j ω) - past i ω

/-- Profit in the second month at recorded prices. -/
noncomputable def recordedProfit (past : Stock → Ω → ℝ) (ω : Ω) : ℝ :=
  average fun i => holding past i ω * M.newReturn i ω

/-- Profit of somebody who pays the part `paid` of every spread: the change of the true price, less this part of half the spread on the way
in and on the way out. Whoever buys at the ask and sells at the bid pays `1`; whoever trades in the middle pays `0`. -/
noncomputable def tradedProfit (paid : ℝ) (past : Stock → Ω → ℝ) (ω : Ω) : ℝ :=
  average fun i => holding past i ω * (M.truePrice .finish i ω - M.truePrice .turn i ω) - paid * M.spread i * |holding past i ω|

/-- Average cost of the round trips when every spread is paid in full. -/
noncomputable def fullCost : ℝ := average fun i => M.spread i * ∫ ω, |holding M.oldReturn i ω| ∂P

/-- What the jumps between bid and ask add to the average profit at recorded prices: a quarter of the squared spread, times
`1 - 1/n` for `n` stocks. -/
noncomputable def bounce : ℝ := (1 - 1 / Fintype.card Stock) * average fun i => M.spread i ^ 2 / 4

/-- Reversal of true prices: minus the expected covariance across stocks between the unexpected true returns of the two months. It is zero
when the news of one month says nothing about the news of the next, either of the same stock or of another one. A stock that others follow
adds to it as well. -/
noncomputable def trueReversal : ℝ :=
  -∫ ω, across (fun i => M.news .second i ω) (fun i => M.news .early i ω + M.news .lastDay i ω) ∂P

/-- The same with the first month cut one day before its end. -/
noncomputable def earlyReversal : ℝ := -∫ ω, across (fun i => M.news .second i ω) (fun i => M.news .early i ω) ∂P

/-- The part of it that each stock makes itself: it comes back in the second month from its own move in the first. -/
noncomputable def comeback : ℝ :=
  (1 - 1 / Fintype.card Stock) * average fun i => -∫ ω, M.news .second i ω * M.news .early i ω ∂P

open Classical in
/-- The part that different stocks make together: `i` goes in the second month where `j` went in the first. -/
noncomputable def following : ℝ :=
  (∑ i, ∑ j ∈ univ.erase i, ∫ ω, M.news .second i ω * M.news .early j ω ∂P) / (Fintype.card Stock * Fintype.card Stock)

end Market

/-! ### Sums over stocks -/

theorem across_eq (x y : Stock → ℝ) : across x y = (∑ i, x i * y i) / Fintype.card Stock
    - (∑ i, ∑ j, x i * y j) / (Fintype.card Stock * Fintype.card Stock) := by
  rcases isEmpty_or_nonempty Stock with h | h
  · simp [across, average]
  · have n : (Fintype.card Stock : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
    simp only [across, average, sub_mul, mul_sub, sum_sub_distrib, ← sum_mul, ← mul_sum, sum_const, card_univ,
      nsmul_eq_mul]
    field_simp
    ring

theorem across_self_nonneg (x : Stock → ℝ) : 0 ≤ across x x :=
  div_nonneg (sum_nonneg fun _ _ => mul_self_nonneg _) (Nat.cast_nonneg _)

theorem average_nonneg {x : Stock → ℝ} (h : ∀ i, 0 ≤ x i) : 0 ≤ average x :=
  div_nonneg (sum_nonneg fun i _ => h i) (Nat.cast_nonneg _)

/-- Buying what fell short of the average and selling the rest earns minus the covariance across stocks. -/
theorem average_holding (past x : Stock → ℝ) :
    (average fun i => (average past - past i) * x i) = -across x past := by
  rcases isEmpty_or_nonempty Stock with h | h
  · simp [across, average]
  · have n : (Fintype.card Stock : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
    have swap : ∑ i, past i * x i = ∑ i, x i * past i := sum_congr rfl fun i _ => mul_comm _ _
    simp only [across_eq, average, sub_mul, sum_sub_distrib, ← mul_sum, ← sum_mul, swap]
    field_simp
    ring

variable {P : Measure Ω}

theorem integrable_across {x y : Stock → Ω → ℝ} (hx : ∀ i, MemLp (x i) 2 P) (hy : ∀ i, MemLp (y i) 2 P) :
    Integrable (fun ω => across (fun i => x i ω) (fun i => y i ω)) P := by
  have product (i j : Stock) : Integrable (fun ω => x i ω * y j ω) P := (hx i).integrable_mul (hy j)
  simp only [across_eq]
  exact ((integrable_finsetSum _ fun i _ => product i i).div_const _).sub
    ((integrable_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j).div_const _)

theorem integral_across {x y : Stock → Ω → ℝ} (hx : ∀ i, MemLp (x i) 2 P) (hy : ∀ i, MemLp (y i) 2 P) :
    ∫ ω, across (fun i => x i ω) (fun i => y i ω) ∂P = (∑ i, ∫ ω, x i ω * y i ω ∂P) / Fintype.card Stock
      - (∑ i, ∑ j, ∫ ω, x i ω * y j ω ∂P) / (Fintype.card Stock * Fintype.card Stock) := by
  have product (i j : Stock) : Integrable (fun ω => x i ω * y j ω) P := (hx i).integrable_mul (hy j)
  simp only [across_eq]
  rw [integral_sub, integral_div, integral_div, integral_finsetSum _ fun i _ => product i i,
    integral_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j]
  · simp only [integral_finsetSum _ fun j _ => product _ j]
  · exact (integrable_finsetSum _ fun i _ => product i i).div_const _
  · exact (integrable_finsetSum _ fun i _ => integrable_finsetSum _ fun j _ => product i j).div_const _

/-- The expected covariance of two sums is the sum of the covariances of their parts if nothing else is related. -/
theorem integral_across_parts [IsProbabilityMeasure P] (a c : Stock → ℝ) {u v b d : Stock → Ω → ℝ}
    (hu : ∀ i, MemLp (u i) 2 P) (hv : ∀ i, MemLp (v i) 2 P) (hb : ∀ i, MemLp (b i) 2 P) (hd : ∀ i, MemLp (d i) 2 P)
    (u0 : ∀ i, ∫ ω, u i ω ∂P = 0) (v0 : ∀ i, ∫ ω, v i ω ∂P = 0) (b0 : ∀ i, ∫ ω, b i ω ∂P = 0)
    (d0 : ∀ i, ∫ ω, d i ω ∂P = 0) (ud : ∀ i j, ∫ ω, u i ω * d j ω ∂P = 0) (bv : ∀ i j, ∫ ω, b i ω * v j ω ∂P = 0) :
    ∫ ω, across (fun i => a i + u i ω + b i ω) (fun i => c i + v i ω + d i ω) ∂P
      = across a c + ∫ ω, across (fun i => u i ω) (fun i => v i ω) ∂P
        + ∫ ω, across (fun i => b i ω) (fun i => d i ω) ∂P := by
  have product (i j : Stock) : ∫ ω, (a i + u i ω + b i ω) * (c j + v j ω + d j ω) ∂P
      = a i * c j + ∫ ω, u i ω * v j ω ∂P + ∫ ω, b i ω * d j ω ∂P := by
    have iu := (hu i).integrable one_le_two
    have iv := (hv j).integrable one_le_two
    have ib := (hb i).integrable one_le_two
    have id := (hd j).integrable one_le_two
    have iuv : Integrable (fun ω => u i ω * v j ω) P := (hu i).integrable_mul (hv j)
    have iud : Integrable (fun ω => u i ω * d j ω) P := (hu i).integrable_mul (hd j)
    have ibv : Integrable (fun ω => b i ω * v j ω) P := (hb i).integrable_mul (hv j)
    have ibd : Integrable (fun ω => b i ω * d j ω) P := (hb i).integrable_mul (hd j)
    have expand : (fun ω => (a i + u i ω + b i ω) * (c j + v j ω + d j ω)) = fun ω =>
        a i * c j + a i * v j ω + a i * d j ω + c j * u i ω + c j * b i ω + u i ω * d j ω + b i ω * v j ω
          + u i ω * v j ω + b i ω * d j ω := by
      funext ω
      ring
    rw [expand]
    rw [integral_add (by fun_prop) ibd, integral_add (by fun_prop) iuv, integral_add (by fun_prop) ibv,
      integral_add (by fun_prop) iud, integral_add (by fun_prop) (ib.const_mul _),
      integral_add (by fun_prop) (iu.const_mul _), integral_add (by fun_prop) (id.const_mul _),
      integral_add (by fun_prop) (iv.const_mul _)]
    simp only [integral_const_mul, integral_const, probReal_univ, one_smul, u0, v0, b0, d0, ud, bv]
    ring
  have hx (i : Stock) : MemLp (fun ω => a i + u i ω + b i ω) 2 P := ((memLp_const (a i)).add (hu i)).add (hb i)
  have hy (i : Stock) : MemLp (fun ω => c i + v i ω + d i ω) 2 P := ((memLp_const (c i)).add (hv i)).add (hd i)
  rw [integral_across hx hy, integral_across hu hv, integral_across hb hd, across_eq]
  simp only [product, sum_add_distrib]
  ring

/-! ### What the spread does to recorded returns -/

namespace Market

/-- The part of a recorded return that comes from the sides of its first and last trade. -/
noncomputable def jump (M : Market P Stock) (t u : Moment) (i : Stock) (ω : Ω) : ℝ :=
  M.spread i / 2 * (M.side u i ω - M.side t i ω)

variable (M : Market P Stock)

theorem newReturn_eq (i : Stock) (ω : Ω) :
    M.newReturn i ω = M.mean i + M.news .second i ω + M.jump .turn .finish i ω := by
  simp only [newReturn, recorded, truePrice, jump]
  ring

theorem oldReturn_eq (i : Stock) (ω : Ω) :
    M.oldReturn i ω = M.mean i + (M.news .early i ω + M.news .lastDay i ω) + M.jump .start .turn i ω := by
  simp only [oldReturn, recorded, truePrice, jump]
  ring

theorem shortReturn_eq (i : Stock) (ω : Ω) :
    M.shortReturn i ω = M.share * M.mean i + M.news .early i ω + M.jump .start .dayBefore i ω := by
  simp only [shortReturn, recorded, truePrice, jump]
  ring

theorem recordedProfit_eq (past : Stock → Ω → ℝ) (ω : Ω) :
    M.recordedProfit past ω = -across (fun i => M.newReturn i ω) (fun i => past i ω) :=
  average_holding (fun i => past i ω) fun i => M.newReturn i ω

variable [IsProbabilityMeasure P]

theorem side_mem (t : Moment) (i : Stock) : MemLp (M.side t i) 2 P :=
  MemLp.of_bound (M.side_measurable t i) 1
    (ae_of_all _ fun ω => by rcases M.side_values t i ω with h | h <;> simp [h])

theorem side_self (t : Moment) (i : Stock) : ∫ ω, M.side t i ω * M.side t i ω ∂P = 1 := by
  have one : (fun ω => M.side t i ω * M.side t i ω) = fun _ => 1 := by
    funext ω
    rcases M.side_values t i ω with h | h <;> simp [h]
  simp [one]

theorem jump_mem (t u : Moment) (i : Stock) : MemLp (M.jump t u i) 2 P :=
  ((M.side_mem u i).sub (M.side_mem t i)).const_mul _

theorem jump_mean (t u : Moment) (i : Stock) : ∫ ω, M.jump t u i ω ∂P = 0 := by
  simp only [jump]
  rw [integral_const_mul, integral_sub ((M.side_mem u i).integrable one_le_two) ((M.side_mem t i).integrable one_le_two),
    M.side_mean, M.side_mean]
  ring

theorem jump_news (t u : Moment) (s : Stretch) (i j : Stock) : ∫ ω, M.jump t u i ω * M.news s j ω ∂P = 0 := by
  have product (v : Moment) : Integrable (fun ω => M.side v i ω * M.news s j ω) P :=
    (M.side_mem v i).integrable_mul (M.news_mem s j)
  have expand : (fun ω => M.jump t u i ω * M.news s j ω)
      = fun ω => M.spread i / 2 * (M.side u i ω * M.news s j ω - M.side t i ω * M.news s j ω) := by
    funext ω
    simp only [jump]
    ring
  rw [expand, integral_const_mul, integral_sub (product u) (product t), M.side_news, M.side_news]
  ring

theorem news_jump (t u : Moment) (s : Stretch) (i j : Stock) : ∫ ω, M.news s i ω * M.jump t u j ω ∂P = 0 := by
  simpa only [mul_comm] using M.jump_news t u s j i

/-- Expected product of two jumps, trade by trade. -/
theorem jump_jump (t u t' u' : Moment) (i j : Stock) : ∫ ω, M.jump t u i ω * M.jump t' u' j ω ∂P
    = M.spread i / 2 * (M.spread j / 2) * (∫ ω, M.side u i ω * M.side u' j ω ∂P - ∫ ω, M.side u i ω * M.side t' j ω ∂P
      - (∫ ω, M.side t i ω * M.side u' j ω ∂P - ∫ ω, M.side t i ω * M.side t' j ω ∂P)) := by
  have product (v w : Moment) : Integrable (fun ω => M.side v i ω * M.side w j ω) P :=
    (M.side_mem v i).integrable_mul (M.side_mem w j)
  have expand : (fun ω => M.jump t u i ω * M.jump t' u' j ω) = fun ω => M.spread i / 2 * (M.spread j / 2)
      * (M.side u i ω * M.side u' j ω - M.side u i ω * M.side t' j ω
        - (M.side t i ω * M.side u' j ω - M.side t i ω * M.side t' j ω)) := by
    funext ω
    simp only [jump]
    ring
  have pair (v : Moment) : Integrable (fun ω => M.side v i ω * M.side u' j ω - M.side v i ω * M.side t' j ω) P :=
    (product v u').sub (product v t')
  rw [expand, integral_const_mul, integral_sub (pair u) (pair t), integral_sub (product u u') (product u t'),
    integral_sub (product t u') (product t t')]

open Classical in
/-- One recorded price ends the first month and starts the second. Both returns contain it, with opposite signs. -/
theorem shared_price [Nonempty Stock] :
    ∫ ω, across (fun i => M.jump .turn .finish i ω) (fun i => M.jump .start .turn i ω) ∂P
      = -((1 - 1 / Fintype.card Stock) * average fun i => M.spread i ^ 2 / 4) := by
  have n : (Fintype.card Stock : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have product (i j : Stock) : ∫ ω, M.jump .turn .finish i ω * M.jump .start .turn j ω ∂P
      = if i = j then -(M.spread i ^ 2 / 4) else 0 := by
    rw [M.jump_jump, M.side_side .finish i .turn j (by simp), M.side_side .finish i .start j (by simp),
      M.side_side .turn i .start j (by simp)]
    split_ifs with h
    · subst h
      rw [M.side_self]
      ring
    · rw [M.side_side .turn i .turn j (by simp [h])]
      ring
  rw [integral_across (M.jump_mem _ _) (M.jump_mem _ _)]
  simp only [product, ite_true, sum_ite_eq, mem_univ, sum_neg_distrib, average]
  field_simp
  ring

/-- Two months that are a day apart have no recorded price in common. -/
theorem no_shared_price :
    ∫ ω, across (fun i => M.jump .turn .finish i ω) (fun i => M.jump .start .dayBefore i ω) ∂P = 0 := by
  have product (i j : Stock) : ∫ ω, M.jump .turn .finish i ω * M.jump .start .dayBefore j ω ∂P = 0 := by
    rw [M.jump_jump, M.side_side .finish i .dayBefore j (by simp), M.side_side .finish i .start j (by simp),
      M.side_side .turn i .dayBefore j (by simp), M.side_side .turn i .start j (by simp)]
    ring
  rw [integral_across (M.jump_mem _ _) (M.jump_mem _ _)]
  simp [product]

end Market

/-! ### The results -/

variable [IsProbabilityMeasure P] (M : Market P Stock)

/-- **The three parts of the average measured profit**, for any number of stocks: a quarter of the squared spread, which is
footnote 21 of the paper, the reversal of true prices, and, against the strategy, the differences between expected
returns, which are Section I.A of the paper. The factor `1 - 1/n` tends to one. -/
theorem recorded_profit [Nonempty Stock] : ∫ ω, M.recordedProfit M.oldReturn ω ∂P
    = M.bounce + M.trueReversal - across M.mean M.mean := by
  have parts := integral_across_parts M.mean M.mean (M.news_mem .second)
    (fun i => (M.news_mem .early i).add (M.news_mem .lastDay i)) (M.jump_mem .turn .finish) (M.jump_mem .start .turn)
    (M.news_mean .second) (fun i => by
      simp only [Pi.add_apply]
      rw [integral_add ((M.news_mem .early i).integrable one_le_two) ((M.news_mem .lastDay i).integrable one_le_two),
        M.news_mean, M.news_mean, add_zero])
    (M.jump_mean .turn .finish) (M.jump_mean .start .turn) (M.news_jump .start .turn .second) (fun i j => by
      have product (s : Stretch) : Integrable (fun ω => M.jump .turn .finish i ω * M.news s j ω) P :=
        (M.jump_mem .turn .finish i).integrable_mul (M.news_mem s j)
      simp only [Pi.add_apply, mul_add]
      rw [integral_add (product .early) (product .lastDay), M.jump_news, M.jump_news, add_zero])
  simp only [M.recordedProfit_eq, integral_neg, M.newReturn_eq, M.oldReturn_eq]
  simp only [Pi.add_apply] at parts
  rw [parts, M.shared_price, Market.trueReversal, Market.bounce]
  ring

/-- **Leaving out the last day removes the spread.** Only the true prices of the shortened month remain. -/
theorem profit_without_last_day :
    ∫ ω, M.recordedProfit M.shortReturn ω ∂P = M.earlyReversal - M.share * across M.mean M.mean := by
  have scaled : across M.mean (fun i => M.share * M.mean i) = M.share * across M.mean M.mean := by
    simp only [across_eq, mul_left_comm _ M.share, ← mul_sum]
    ring
  simp only [M.recordedProfit_eq, integral_neg, M.newReturn_eq, M.shortReturn_eq]
  rw [integral_across_parts M.mean (fun i => M.share * M.mean i) (M.news_mem .second) (M.news_mem .early)
    (M.jump_mem .turn .finish) (M.jump_mem .start .dayBefore) (M.news_mean .second) (M.news_mean .early)
    (M.jump_mean .turn .finish) (M.jump_mean .start .dayBefore) (M.news_jump .start .dayBefore .second)
    (M.jump_news .turn .finish .early), M.no_shared_price, scaled, Market.earlyReversal]
  ring

omit [IsProbabilityMeasure P] in
/-- The reversal across stocks is what each stock makes itself plus what they make together. -/
theorem two_sources [Nonempty Stock] : M.earlyReversal = M.comeback + M.following := by
  classical
  have n : (Fintype.card Stock : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
  have split (i : Stock) := (add_sum_erase univ (fun j => ∫ ω, M.news .second i ω * M.news .early j ω ∂P) (mem_univ i)).symm
  rw [Market.earlyReversal, integral_across (M.news_mem .second) (M.news_mem .early), sum_congr rfl fun i _ => split i,
    sum_add_distrib, Market.comeback, Market.following, average, sum_neg_distrib]
  convert_to _ = (1 - 1 / (Fintype.card Stock : ℝ)) * (-(∑ i, ∫ ω, M.news .second i ω * M.news .early i ω ∂P) / Fintype.card Stock)
    + (∑ i, ∑ j ∈ univ.erase i, ∫ ω, M.news .second i ω * M.news .early j ω ∂P) / (Fintype.card Stock * Fintype.card Stock)
  field_simp
  ring

/-- **The author's reading, and what it leaves open.** Without the last day the spread adds nothing to the average profit, and differences
in expected returns only lower it. So a profit that is left comes from true prices: some stock comes back itself, or some stock `i`
follows another one, `j`, a month later (Lo and MacKinlay, 1990). The profit alone does not say which. -/
theorem profit_without_last_day_has_two_sources [Nonempty Stock] :
    ∫ ω, M.recordedProfit M.shortReturn ω ∂P = M.comeback + M.following - M.share * across M.mean M.mean
      ∧ (0 < ∫ ω, M.recordedProfit M.shortReturn ω ∂P →
        (∃ i, ∫ ω, M.news .second i ω * M.news .early i ω ∂P < 0)
          ∨ ∃ i j, i ≠ j ∧ 0 < ∫ ω, M.news .second i ω * M.news .early j ω ∂P) := by
  have parts := profit_without_last_day M
  rw [two_sources] at parts
  refine ⟨parts, fun profit => ?_⟩
  by_contra! neither
  have against := mul_nonneg M.share_nonneg (across_self_nonneg M.mean)
  have several : (1 : ℝ) ≤ Fintype.card Stock := Nat.one_le_cast.mpr Fintype.card_pos
  have own : M.comeback ≤ 0 := mul_nonpos_of_nonneg_of_nonpos
    (sub_nonneg.2 ((div_le_one (by linarith)).2 several))
    (div_nonpos_of_nonpos_of_nonneg (sum_nonpos fun i _ => neg_nonpos.2 (neither.1 i)) (Nat.cast_nonneg _))
  have others : M.following ≤ 0 := div_nonpos_of_nonpos_of_nonneg
    (sum_nonpos fun i _ => sum_nonpos fun j other => neither.2 i j (by classical exact (ne_of_mem_erase other).symm)) (by positivity)
  linarith

/-! ### Somebody has to pay the spread -/

theorem oldReturn_mem (i : Stock) : MemLp (M.oldReturn i) 2 P := by
  have parts := ((memLp_const (M.mean i)).add ((M.news_mem .early i).add (M.news_mem .lastDay i))).add
    (M.jump_mem .start .turn i)
  exact parts.ae_eq (ae_of_all _ fun ω => (M.oldReturn_eq i ω).symm)

theorem holding_mem (i : Stock) : MemLp (Market.holding M.oldReturn i) 2 P := by
  have mean : MemLp (fun ω => average fun j => M.oldReturn j ω) 2 P := by
    simp only [average, div_eq_mul_inv]
    exact (memLp_finsetSum _ fun j _ => oldReturn_mem M j).mul_const _
  exact mean.sub (oldReturn_mem M i)

/-- **What a trader keeps.** The spread that made the profit look larger is now a cost. The trader gains on average only
if true prices reverse by more than the differences between expected returns and the part of the spread that they pay. -/
theorem traded_profit (paid : ℝ) : ∫ ω, M.tradedProfit paid M.oldReturn ω ∂P
    = M.trueReversal - across M.mean M.mean - paid * M.fullCost := by
  have second (i : Stock) : MemLp (M.news .second i) 2 P := M.news_mem .second i
  have first (i : Stock) : MemLp (fun ω => M.news .early i ω + M.news .lastDay i ω) 2 P :=
    (M.news_mem .early i).add (M.news_mem .lastDay i)
  have change (i : Stock) : MemLp (fun ω => M.mean i + M.news .second i ω) 2 P := (memLp_const _).add (second i)
  have size (i : Stock) : Integrable (fun ω => |Market.holding M.oldReturn i ω|) P :=
    ((holding_mem M i).integrable one_le_two).abs
  have rewrite_profit : M.tradedProfit paid M.oldReturn = fun ω =>
      -across (fun i => M.mean i + M.news .second i ω) (fun i => M.oldReturn i ω)
        - (∑ i, paid * M.spread i * |Market.holding M.oldReturn i ω|) / Fintype.card Stock := by
    funext ω
    rw [← average_holding (fun i => M.oldReturn i ω) fun i => M.mean i + M.news .second i ω]
    simp only [Market.tradedProfit, Market.truePrice, Market.holding, average, sum_sub_distrib, sub_div, add_sub_cancel_left]
  have parts := integral_across_parts M.mean M.mean (b := fun _ _ => 0) second first (fun _ => memLp_const 0)
    (M.jump_mem .start .turn) (M.news_mean .second) (fun i => by
      rw [integral_add ((M.news_mem .early i).integrable one_le_two) ((M.news_mem .lastDay i).integrable one_le_two),
        M.news_mean, M.news_mean, add_zero])
    (by simp) (M.jump_mean .start .turn) (M.news_jump .start .turn .second) (by simp)
  have none (y : Stock → ℝ) : across (fun _ => 0) y = 0 := by simp [across, average]
  simp only [add_zero, none, integral_zero, ← M.oldReturn_eq] at parts
  have earned : Integrable (fun ω => -across (fun i => M.mean i + M.news .second i ω) fun i => M.oldReturn i ω) P :=
    (integrable_across change (oldReturn_mem M)).neg
  have costs : Integrable (fun ω => (∑ i, paid * M.spread i * |Market.holding M.oldReturn i ω|) / Fintype.card Stock) P :=
    (integrable_finsetSum _ fun i _ => (size i).const_mul _).div_const _
  simp only [rewrite_profit]
  rw [integral_sub earned costs, integral_neg, parts, integral_div,
    integral_finsetSum _ fun i _ => (size i).const_mul _]
  simp only [integral_const_mul, Market.trueReversal, Market.fullCost, average, mul_assoc, ← mul_sum]
  ring

omit [IsProbabilityMeasure P] in
/-- Paying the spread costs something or nothing, never less. -/
theorem fullCost_nonneg : 0 ≤ M.fullCost :=
  average_nonneg fun i => mul_nonneg (M.spread_nonneg i) (integral_nonneg fun _ => abs_nonneg _)

/-- **The spread is not a profit.** If true prices neither come back nor follow each other, nobody who pays a part of the spread,
or who trades in the middle and pays none, gains on average, however large the average profit at recorded prices is. -/
theorem spread_is_not_a_profit (random_walk : M.trueReversal = 0) {paid : ℝ} (pays : 0 ≤ paid) :
    ∫ ω, M.tradedProfit paid M.oldReturn ω ∂P ≤ 0 := by
  have cost := mul_nonneg pays (fullCost_nonneg M)
  have against := across_self_nonneg M.mean
  rw [traded_profit, random_walk]
  linarith

/-! ### A market in which nothing can be predicted -/

/-- A fair coin for every recorded price and every stretch of time of every stock. -/
abbrev Coins (Stock : Type*) := (Moment ⊕ Stretch) × Stock → Bool

open Classical in
/-- All outcomes of the coins are equally likely. -/
noncomputable def fair (Stock : Type*) [Fintype Stock] : Measure (Coins Stock) := Measure.uniformOfFinset univ

instance : IsProbabilityMeasure (fair Stock) := by
  classical
  refine ⟨?_⟩
  rw [fair, Measure.uniformOfFinset_apply]
  simp only [Set.mem_univ, filter_true]
  exact ENNReal.div_self (by simp) (by simp)

/-- `1` for heads, `-1` for tails. -/
def face (heads : Bool) : ℝ := if heads then 1 else -1

theorem face_not (heads : Bool) : face (!heads) = -face heads := by cases heads <;> simp [face]

/-- What changes its sign when one coin is turned over is zero on average. -/
theorem integral_of_turned (coin : (Moment ⊕ Stretch) × Stock) (f : Coins Stock → ℝ)
    (h : ∀ ω ω' : Coins Stock, ω' coin = (!ω coin) → (∀ c, c ≠ coin → ω' c = ω c) → f ω' = -f ω) :
    ∫ ω, f ω ∂fair Stock = 0 := by
  classical
  have turned : Function.Involutive fun ω : Coins Stock => Function.update ω coin (!ω coin) := fun ω => by simp
  have same : ∑ ω, f (Function.update ω coin (!ω coin)) = ∑ ω, f ω := Equiv.sum_comp turned.toPerm f
  have opposite (ω : Coins Stock) : f (Function.update ω coin (!ω coin)) = -f ω :=
    h ω _ (by simp) fun c other => by simp [other]
  simp only [opposite, sum_neg_distrib] at same
  have zero : ∑ ω, f ω = 0 := by linarith
  have equal (ω : Coins Stock) : (fair Stock).real {ω} = (Fintype.card (Coins Stock) : ℝ)⁻¹ := by
    simp [fair, measureReal_def]
  simp only [integral_fintype .of_finite, equal, smul_eq_mul, ← mul_sum, zero, mul_zero]

/-- The market of Roll (1984). True prices follow random walks: every stretch of time moves stock `i` up or down by
`move i`. Every recorded price is at the ask or at the bid. Each coin is independent of all others. -/
noncomputable def coinMarket (growth : ℝ) (move spread : Stock → ℝ) (nonneg : ∀ i, 0 ≤ spread i) :
    Market (fair Stock) Stock where
  mean _ := growth
  share := 1
  spread := spread
  news s i ω := move i * face (ω (.inr s, i))
  side t i ω := face (ω (.inl t, i))
  share_nonneg := zero_le_one
  spread_nonneg := nonneg
  news_mem _ _ := MemLp.of_discrete
  news_mean s i := integral_of_turned (.inr s, i) _ fun ω ω' here _ => by rw [here, face_not]; ring
  side_measurable _ _ := .of_discrete
  side_values t i ω := by cases ω (.inl t, i) <;> simp [face]
  side_mean t i := integral_of_turned (.inl t, i) _ fun ω ω' here _ => by rw [here, face_not]
  side_news t i s j := integral_of_turned (.inl t, i) _ fun ω ω' here others => by
    rw [here, others (.inr s, j) (by simp), face_not]; ring
  side_side t i u j different := integral_of_turned (.inl t, i) _ fun ω ω' here others => by
    rw [here, others (.inl u, j) fun same => different (by simpa using same.symm), face_not]; ring

/-- **The spread alone looks like a reversal.** All assumptions hold in this market, its true prices cannot be predicted,
the profit at recorded prices is positive, and nobody who pays the spread or a part of it gains. -/
theorem spread_looks_like_reversal [Nontrivial Stock] (growth : ℝ) (move spread : Stock → ℝ) (positive : ∀ i, 0 < spread i) :
    let M := coinMarket growth move spread fun i => (positive i).le
    M.trueReversal = 0 ∧ 0 < ∫ ω, M.recordedProfit M.oldReturn ω ∂fair Stock
      ∧ ∀ paid ≥ 0, ∫ ω, M.tradedProfit paid M.oldReturn ω ∂fair Stock ≤ 0 := by
  intro M
  have random_walk : M.trueReversal = 0 := by
    have product (i j : Stock) :
        ∫ ω, M.news .second i ω * (M.news .early j ω + M.news .lastDay j ω) ∂fair Stock = 0 :=
      integral_of_turned (.inr .second, i) _ fun ω ω' here others => by
        change move i * face (ω' _) * (move j * face (ω' _) + move j * face (ω' _)) = _
        rw [here, others (.inr .early, j) (by simp), others (.inr .lastDay, j) (by simp), face_not]
        change _ = -(move i * face _ * (move j * face _ + move j * face _))
        ring
    rw [Market.trueReversal, integral_across (y := fun i ω => M.news .early i ω + M.news .lastDay i ω)
      (M.news_mem .second) fun i => (M.news_mem .early i).add (M.news_mem .lastDay i)]
    simp [product]
  refine ⟨random_walk, ?_, fun _ pays => spread_is_not_a_profit M random_walk pays⟩
  have same_mean : across M.mean M.mean = 0 := by
    have n : (Fintype.card Stock : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr Fintype.card_ne_zero
    simp [M, coinMarket, across, average, n]
  have several : (1 : ℝ) < Fintype.card Stock := Nat.one_lt_cast.mpr Fintype.one_lt_card
  have share : 0 < 1 - 1 / (Fintype.card Stock : ℝ) := by
    rw [sub_pos, div_lt_one (by linarith)]
    exact several
  have squares : 0 < average fun i => M.spread i ^ 2 / 4 :=
    div_pos (sum_pos (fun i _ => by have := positive i; change 0 < spread i ^ 2 / 4; positivity) univ_nonempty) (by linarith)
  rw [recorded_profit, random_walk, same_mean, add_zero, sub_zero]
  exact mul_pos share squares

/-! ### A market in which one stock follows another -/

/-- Two stocks. In the second month the stock `true` makes the move that the stock `false` made in the first. All other moves are
coins of their own. -/
noncomputable def followerMarket (growth : ℝ) (spread : Bool → ℝ) (nonneg : ∀ i, 0 ≤ spread i) : Market (fair Bool) Bool :=
  { coinMarket growth (fun _ => 1) spread nonneg with
    news := fun s i ω => match s, i with
      | .second, true => face (ω (.inr .early, false))
      | s, i => face (ω (.inr s, i))
    news_mem := fun _ _ => MemLp.of_discrete
    news_mean := fun s i => by
      have own (s : Stretch) (i : Bool) : ∫ ω, face (ω (.inr s, i)) ∂fair Bool = 0 :=
        integral_of_turned (.inr s, i) _ fun ω ω' here _ => by rw [here, face_not]
      cases s <;> cases i <;> exact own _ _
    side_news := fun t i s j => integral_of_turned (.inl t, i) _ fun ω ω' here others => by
      change face (ω' _) * _ = -(face (ω _) * _)
      cases s <;> cases j <;> simp only [here, others (.inr _, _) (by simp), face_not, neg_mul] }

/-- **Followers look like a reversal.** No stock says anything about its own next month, and buying losers against winners still
earns a quarter, without the last day and so without the spread. Buying a stock only because it fell itself would earn nothing here:
the gain comes from what the other stock did. -/
theorem followers_look_like_reversal (growth : ℝ) (spread : Bool → ℝ) (nonneg : ∀ i, 0 ≤ spread i) :
    let M := followerMarket growth spread nonneg
    (∀ i, ∫ ω, M.news .second i ω * M.news .early i ω ∂fair Bool = 0)
      ∧ ∫ ω, M.recordedProfit M.shortReturn ω ∂fair Bool = 1 / 4 := by
  intro M
  have own (i : Bool) : ∫ ω, M.news .second i ω * M.news .early i ω ∂fair Bool = 0 :=
    integral_of_turned (.inr .early, i) _ fun ω ω' here others => by
      cases i
      · change face (ω' (.inr .second, false)) * face (ω' (.inr .early, false)) = -(face (ω _) * face (ω _))
        rw [here, others (.inr .second, false) (by simp), face_not, mul_neg]
      · change face (ω' (.inr .early, false)) * face (ω' (.inr .early, true)) = -(face (ω _) * face (ω _))
        rw [here, others (.inr .early, false) (by simp), face_not, mul_neg]
  have back : ∫ ω, M.news .second false ω * M.news .early true ω ∂fair Bool = 0 :=
    integral_of_turned (.inr .early, true) _ fun ω ω' here others => by
      change face (ω' (.inr .second, false)) * face (ω' (.inr .early, true)) = -(face (ω _) * face (ω _))
      rw [here, others (.inr .second, false) (by simp), face_not, mul_neg]
  have follows : ∫ ω, M.news .second true ω * M.news .early false ω ∂fair Bool = 1 := by
    have one : (fun ω => M.news .second true ω * M.news .early false ω) = fun _ => 1 := by
      funext ω
      change face (ω (.inr .early, false)) * face (ω (.inr .early, false)) = 1
      cases ω (.inr .early, false) <;> simp [face]
    simp [one]
  have same_mean : across M.mean M.mean = 0 := by simp [M, followerMarket, coinMarket, across, average]
  refine ⟨own, ?_⟩
  rw [profit_without_last_day, same_mean, Market.earlyReversal, integral_across (M.news_mem .second) (M.news_mem .early)]
  simp only [Fintype.sum_bool, own, back, follows, Fintype.card_bool]
  norm_num

end ShortTermReversal
