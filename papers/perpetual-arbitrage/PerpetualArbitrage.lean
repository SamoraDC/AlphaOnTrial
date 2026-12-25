module

public import Common
public import Mathlib.Algebra.Order.Floor.Semiring

/-!
# He, Manela, Ross and von Wachter: why a perpetual that is too dear can be sold without knowing when the gap will close

A perpetual never expires, so nothing forces its price to meet the price of the coin on a given day. What replaces the last day is the
funding: the wider the gap, the more the buyers pay to the sellers. The paper sells one perpetual, buys `fair` coins with borrowed
money and calls this an arbitrage of random maturity. Time runs in steps here, one per payment of funding, and prices may jump at will.
-/

@[expose] public section

open Finset

namespace PerpetualArbitrage

/-- The terms of the contract and of the loan, per step. `rate` is the function `Φ` of the paper, which turns the premium
`(F - S) / F` into the funding that buyers pay; `x` is the premium at which funding is as high as the interest `r`. -/
structure Terms where
  rate : ℝ → ℝ
  r : ℝ
  x : ℝ
  /-- Borrowing is not subsidised. -/
  r_nonneg : 0 ≤ r
  /-- The price of the perpetual at the fair premium is finite and positive. -/
  x_lt_one : x < 1
  /-- A wider gap never costs the buyers less (Assumption 3). -/
  mono : Monotone rate
  at_x : rate x = r
  /-- Beyond the fair premium funding is higher than interest (the case of a single point in Proposition 1). -/
  beyond : ∀ y, x < y → r < rate y

namespace Terms

variable (C : Terms) (F S : ℕ → ℝ)

/-- The number of coins that one perpetual is worth: the constant `λ` of equation (4). -/
noncomputable def fair : ℝ := (1 - C.x)⁻¹

/-- How much too dear the perpetual is, in dollars. -/
noncomputable def gap (t : ℕ) : ℝ := F t - C.fair * S t

/-- Funding received less interest paid in one step. -/
noncomputable def carry (t : ℕ) : ℝ := C.rate ((F t - S t) / F t) * F t - C.r * (C.fair * S t)

/-- Result of the trade after `T` steps, before trading costs: one perpetual sold, `fair` coins bought with borrowed money. -/
noncomputable def payoff (T : ℕ) : ℝ :=
  ∑ t ∈ range T, (C.fair * (S (t + 1) - S t) - (F (t + 1) - F t) + C.carry F S t)

theorem fair_pos : 0 < C.fair := inv_pos.mpr (by linarith [C.x_lt_one])

/-- Equation (5): the first gap, less the gap that is left, plus everything that funding brought beyond the interest. -/
theorem payoff_eq (T : ℕ) : C.payoff F S T = C.gap F S 0 - C.gap F S T + ∑ t ∈ range T, C.carry F S t := by
  induction T with
  | zero => simp [payoff]
  | succ T ih =>
    rw [payoff, sum_range_succ, ← payoff, ih, sum_range_succ]
    simp only [gap]
    ring

/-- The premium beyond the fair one is the gap in units of the price. -/
theorem premium_beyond {t : ℕ} (pos : 0 < F t) : (F t - S t) / F t - C.x = C.gap F S t / (C.fair * F t) := by
  have h : (1 : ℝ) - C.x ≠ 0 := by linarith [C.x_lt_one]
  unfold gap fair
  field_simp
  ring

theorem carry_eq (t : ℕ) : C.carry F S t = (C.rate ((F t - S t) / F t) - C.r) * F t + C.r * C.gap F S t := by
  unfold carry gap
  ring

/-- While the perpetual is not too cheap, waiting costs nothing. -/
theorem carry_nonneg {t : ℕ} (pos : 0 < F t) (wide : 0 ≤ C.gap F S t) : 0 ≤ C.carry F S t := by
  have far : C.x ≤ (F t - S t) / F t := by
    have := C.premium_beyond F S pos
    have : 0 ≤ C.gap F S t / (C.fair * F t) := div_nonneg wide (mul_pos C.fair_pos pos).le
    linarith
  have high : C.r ≤ C.rate ((F t - S t) / F t) := C.at_x ▸ C.mono far
  rw [carry_eq]
  exact add_nonneg (mul_nonneg (by linarith) pos.le) (mul_nonneg C.r_nonneg wide)

/-- **When the prices meet, the trade has earned the whole first gap or more**, on every path, however long it took and however the coin moved. So
the rule of the paper, which opens beyond the cost of a round trip and closes at the fair price, never loses a trade. -/
theorem pays_when_prices_meet {cost : ℝ} {T : ℕ} (pos : ∀ t, 0 < F t) (opened : cost < C.gap F S 0)
    (waited : ∀ t < T, 0 < C.gap F S t) (met : C.gap F S T ≤ 0) : 0 < C.payoff F S T - cost := by
  have : 0 ≤ ∑ t ∈ range T, C.carry F S t := sum_nonneg fun t h => C.carry_nonneg F S (pos t) (waited t (mem_range.mp h)).le
  rw [payoff_eq]
  linarith

/-- **An arbitrage of random maturity** (Propositions 1 and 3). The prices need not meet at all. If the first gap is larger than the cost, and the
price of the perpetual and the gap stay within some bounds, there is a last day `N`, known at the start, by which every path has offered a moment to
close with a profit after costs: either the gap has narrowed, or it has stayed wide and funding has paid for it. -/
theorem random_maturity_arbitrage {cost ε low high widest : ℝ} (hε : 0 < ε) (hlow : 0 < low) (hhigh : low ≤ high) :
    ∃ N : ℕ, ∀ F S : ℕ → ℝ, (∀ t, low ≤ F t ∧ F t ≤ high) → (∀ t, C.gap F S t ≤ widest) → cost + ε ≤ C.gap F S 0 →
      ∃ T ≤ N, ε / 2 ≤ C.payoff F S T - cost := by
  have hfair := C.fair_pos
  have hhigh0 : 0 < high := by linarith
  -- the premium that belongs to a gap of ε / 2, and what it brings per step
  let δ := ε / 2 / (C.fair * high)
  have hδ : 0 < δ := by positivity
  have hα : 0 < C.rate (C.x + δ) - C.r := by linarith [C.beyond (C.x + δ) (by linarith)]
  obtain ⟨N, hN⟩ := exists_nat_ge (widest / ((C.rate (C.x + δ) - C.r) * low))
  refine ⟨N, fun F S bounds narrow opened => ?_⟩
  have pos t : 0 < F t := hlow.trans_le (bounds t).1
  by_cases met : ∃ t, t ≤ N ∧ C.gap F S t ≤ ε / 2
  · classical
    -- the first moment at which the gap has narrowed
    have first := Nat.find_spec met
    refine ⟨Nat.find met, first.1, ?_⟩
    have : 0 ≤ ∑ t ∈ range (Nat.find met), C.carry F S t := by
      refine sum_nonneg fun t h => C.carry_nonneg F S (pos t) ?_
      have before := mem_range.mp h
      by_contra negative
      exact Nat.find_min met before ⟨before.le.trans first.1, by linarith⟩
    rw [payoff_eq]
    linarith [first.2]
  · push Not at met
    refine ⟨N, le_rfl, ?_⟩
    have paid : ∀ t ∈ range N, (C.rate (C.x + δ) - C.r) * low ≤ C.carry F S t := by
      intro t h
      have wide := met t (mem_range.mp h).le
      have far : C.x + δ ≤ (F t - S t) / F t := by
        have e := C.premium_beyond F S (pos t)
        have : δ ≤ C.gap F S t / (C.fair * F t) := by
          apply div_le_div₀ (by linarith) wide.le (mul_pos hfair (pos t))
          exact mul_le_mul_of_nonneg_left (bounds t).2 hfair.le
        linarith
      have more := C.mono far
      rw [carry_eq]
      have : (C.rate (C.x + δ) - C.r) * low ≤ (C.rate ((F t - S t) / F t) - C.r) * F t :=
        mul_le_mul (by linarith) (bounds t).1 hlow.le (by linarith)
      have : 0 ≤ C.r * C.gap F S t := mul_nonneg C.r_nonneg (by linarith)
      linarith
    have total := card_nsmul_le_sum (range N) _ _ paid
    rw [card_range, nsmul_eq_mul] at total
    rw [div_le_iff₀ (mul_pos hα hlow)] at hN
    rw [payoff_eq]
    linarith [narrow N]

/-- **The same trade can ruin before it pays.** For every sum of money that a trader can lose there is a path on which they have lost more after
one step, although the prices meet at the next step and the trade would have paid. -/
theorem can_ruin_before_it_pays (cost money : ℝ) :
    ∃ F S : ℕ → ℝ, (∀ t, 0 < F t ∧ 0 < S t) ∧ cost < C.gap F S 0 ∧ C.payoff F S 1 < -money ∧
      C.gap F S 2 = 0 ∧ 0 < C.payoff F S 2 - cost := by
  have hfair := C.fair_pos
  let start := C.fair + |cost| + 1
  let first := C.rate ((start - 1) / start) * start - C.r * (C.fair * 1)
  let top := start + |first| + |money| + 1
  let F : ℕ → ℝ := fun t => if t = 0 then start else if t = 1 then top else C.fair
  have hstart : 0 < start := by positivity
  have htop : 0 < top := by positivity
  have pos t : 0 < F t := by
    simp only [F]
    split_ifs <;> assumption
  have opened : cost < C.gap F (fun _ => 1) 0 := by
    simp only [gap, F, ite_true, mul_one, start]
    linarith [le_abs_self cost]
  have met : C.gap F (fun _ => 1) 2 = 0 := by simp [gap, F]
  refine ⟨F, fun _ => 1, fun t => ⟨pos t, one_pos⟩, opened, ?_, met, ?_⟩
  · have e : C.payoff F (fun _ => 1) 1 = start - top + first := by simp [payoff, carry, F, first]
    rw [e]
    simp only [top]
    linarith [le_abs_self first, le_abs_self money]
  · refine C.pays_when_prices_meet F _ pos opened (fun t h => ?_) met.le
    interval_cases t
    · have := le_abs_self cost
      simp only [gap, F, ite_true, mul_one, start]
      linarith [abs_nonneg cost]
    · simp only [gap, F, one_ne_zero, ite_false, ite_true, mul_one, top, start]
      linarith [abs_nonneg cost, abs_nonneg first, abs_nonneg money]

end Terms

/-- Binance (equation 7): the premium itself, pulled towards `ι` by at most `γ`. -/
noncomputable def binance (ι γ p : ℝ) : ℝ := p + min (max (ι - p) (-γ)) γ

/-- The terms of Binance satisfy the assumptions whenever money costs less than `ι`; the fair premium is then `r - γ`, so that a perpetual at the
price of its coin is already too dear (Corollary 2). With `ι` = 0.01% and `γ` = 0.05% per eight hours this is the case of the study. -/
noncomputable def binanceTerms (ι γ r : ℝ) (hγ : 0 < γ) (h0 : 0 ≤ r) (cheap : r < ι) (small : ι < 1) : Terms where
  rate := binance ι γ
  r := r
  x := r - γ
  r_nonneg := h0
  x_lt_one := by linarith
  mono := by
    intro p q h
    unfold binance
    rcases max_cases (ι - p) (-γ) with ⟨a, _⟩ | ⟨a, _⟩ <;> rcases max_cases (ι - q) (-γ) with ⟨b, _⟩ | ⟨b, _⟩ <;>
      rw [a, b] <;> rcases min_cases (ι - p) γ with ⟨c, _⟩ | ⟨c, _⟩ <;> rcases min_cases (ι - q) γ with ⟨d, _⟩ | ⟨d, _⟩ <;>
      rcases min_cases (-γ) γ with ⟨e, _⟩ | ⟨e, _⟩ <;> simp only [c, d, e] <;> linarith
  at_x := by
    unfold binance
    rw [max_eq_left (by linarith), min_eq_right (by linarith)]
    ring
  beyond := by
    intro y h
    unfold binance
    rcases max_cases (ι - y) (-γ) with ⟨a, _⟩ | ⟨a, _⟩ <;> rw [a]
    · rcases min_cases (ι - y) γ with ⟨c, _⟩ | ⟨c, _⟩ <;> rw [c] <;> linarith
    · rw [min_eq_left (by linarith)]
      linarith

end PerpetualArbitrage
