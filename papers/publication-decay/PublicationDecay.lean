module

public import Common

/-!
# McLean and Pontiff (2016): what a fall after publication contains

Their regression separates the months between the end of a sample and its publication from the months after publication. They read the
first fall as the most that luck can explain, and the extra fall as the work of investors who read the paper. Here both readings are
derived from one model of selected signals, so that each shows the assumption it needs. A signal is a pair `(t, e)`: its true effect
and the luck in its sample. It is published when `t + e` exceeds a bar.
-/

@[expose] public section

open MeasureTheory Set

namespace PublicationDecay

/-- The signals that pass the bar for publication. -/
def published (bar : ℝ) : Set (ℝ × ℝ) := {x | bar < x.1 + x.2}

/-- Average of `f` over the published signals. True effect and luck are independent. -/
noncomputable def average (effects noise : Measure ℝ) (bar : ℝ) (f : ℝ × ℝ → ℝ) : ℝ :=
  (∫ x in published bar, f x ∂(effects.prod noise)) / (effects.prod noise).real (published bar)

/-- The average return of the published signals in their own samples: true effect plus luck. -/
noncomputable def averageInSample (effects noise : Measure ℝ) (bar : ℝ) : ℝ := average effects noise bar fun x => x.1 + x.2

/-- The average true effect of the same signals: what later data show if nothing changes. -/
noncomputable def averageLater (effects noise : Measure ℝ) (bar : ℝ) : ℝ := average effects noise bar fun x => x.1

/-- The average luck of the published signals. -/
noncomputable def selectionBias (effects noise : Measure ℝ) (bar : ℝ) : ℝ := average effects noise bar fun x => x.2

/-- Luck with mean zero has a positive sum above `b` exactly when it can fall on both sides of `b`. -/
theorem luck_above_pos_iff (noise : Measure ℝ) [IsProbabilityMeasure noise] (integrable : Integrable (fun e => e) noise)
    (centred : ∫ e, e ∂noise = 0) (b : ℝ) : 0 < ∫ e in Ioi b, e ∂noise ↔ 0 < noise (Iic b) ∧ 0 < noise (Ioi b) := by
  have split := integral_add_compl (measurableSet_Ioi (a := b)) integrable
  rw [centred, compl_Ioi] at split
  constructor
  · refine fun positive => ⟨pos_iff_ne_zero.2 fun none => ?_, pos_iff_ne_zero.2 fun none => ?_⟩
    · rw [setIntegral_measure_zero _ none] at split
      linarith
    · rw [setIntegral_measure_zero _ none] at positive
      exact lt_irrefl _ positive
  · rintro ⟨below, above⟩
    rcases le_or_gt 0 b with h | h
    · rw [setIntegral_pos_iff_support_of_nonneg_ae
        ((ae_restrict_iff' measurableSet_Ioi).2 (ae_of_all _ fun e he => (h.trans_lt he).le)) integrable.integrableOn]
      exact above.trans_le (measure_mono fun e he => ⟨(h.trans_lt he).ne', he⟩)
    · have : 0 < ∫ e in Iic b, -e ∂noise := by
        rw [setIntegral_pos_iff_support_of_nonneg_ae
          ((ae_restrict_iff' measurableSet_Iic).2 (ae_of_all _ fun e he => neg_nonneg.2 (le_trans he h.le))) integrable.neg.integrableOn]
        exact below.trans_le (measure_mono fun e he => ⟨neg_ne_zero.2 (lt_of_le_of_lt he h).ne, he⟩)
      rw [integral_neg] at this
      linarith

/-- **Selection alone lowers later returns, and exactly when luck has a say.** With no trader involved the published signals show less
after their samples than in them if and only if some of the true effects (a set of positive probability) lie where luck decides: with
bad luck the signal stays below the bar, with good luck it passes. If the bar is below every estimate, or nothing is left to luck, the
two averages are equal. -/
theorem selection_alone_lowers_later_returns (effects noise : Measure ℝ) [IsProbabilityMeasure effects]
    [IsProbabilityMeasure noise] (effects_integrable : Integrable (fun t => t) effects)
    (noise_integrable : Integrable (fun e => e) noise) (centred : ∫ e, e ∂noise = 0) (bar : ℝ) :
    averageLater effects noise bar < averageInSample effects noise bar
      ↔ 0 < effects {t | 0 < noise (Iic (bar - t)) ∧ 0 < noise (Ioi (bar - t))} := by
  have measurable : MeasurableSet (published bar) := measurableSet_lt measurable_const (measurable_fst.add measurable_snd)
  have first : Integrable (fun x : ℝ × ℝ => x.1) (effects.prod noise) := effects_integrable.comp_fst noise
  have second : Integrable (fun x : ℝ × ℝ => x.2) (effects.prod noise) := noise_integrable.comp_snd effects
  have slice : ∀ t, ∫ e, (published bar).indicator (fun x => x.2) (t, e) ∂noise = ∫ e in Ioi (bar - t), e ∂noise := fun t => by
    rw [← integral_indicator measurableSet_Ioi]
    congr 1
    funext e
    by_cases passes : bar < t + e <;> simp [published, indicator, sub_lt_iff_lt_add', passes]
  have luck : ∫ x in published bar, x.2 ∂(effects.prod noise) = ∫ t, ∫ e in Ioi (bar - t), e ∂noise ∂effects := by
    rw [← integral_indicator measurable, integral_prod _ (second.indicator measurable)]
    simp only [slice]
  have decided : 0 < ∫ x in published bar, x.2 ∂(effects.prod noise)
      ↔ 0 < effects {t | 0 < noise (Iic (bar - t)) ∧ 0 < noise (Ioi (bar - t))} := by
    have average_int : Integrable (fun t => ∫ e in Ioi (bar - t), e ∂noise) effects := by
      simpa only [slice] using (second.indicator measurable).integral_prod_left
    rw [luck, integral_pos_iff_support_of_nonneg
      (fun t => Common.noise_above_threshold_nonneg noise noise_integrable centred _) average_int]
    have : Function.support (fun t => ∫ e in Ioi (bar - t), e ∂noise)
        = {t | 0 < noise (Iic (bar - t)) ∧ 0 < noise (Ioi (bar - t))} := by
      ext t
      refine Iff.trans ?_ (luck_above_pos_iff noise noise_integrable centred _)
      exact ⟨fun h => lt_of_le_of_ne (Common.noise_above_threshold_nonneg noise noise_integrable centred _) h.symm, fun h => h.ne'⟩
    rw [this]
  rw [← decided, averageLater, averageInSample, average, average, integral_add first.integrableOn second.integrableOn]
  rcases (measureReal_nonneg (μ := effects.prod noise) (s := published bar)).eq_or_lt with none | some
  · have : (effects.prod noise) (published bar) = 0 := (measureReal_eq_zero_iff).1 none.symm
    simp [setIntegral_measure_zero _ this]
  · rw [div_lt_div_iff_of_pos_right some, lt_add_iff_pos_right]

/-- The condition can hold: every signal is worthless, luck is a fair coin with the values 1 and -1, and the bar is 0. -/
example : averageLater (Measure.dirac 0) ((2⁻¹ : ENNReal) • Measure.dirac 1 + (2⁻¹ : ENNReal) • Measure.dirac (-1)) 0
    < averageInSample (Measure.dirac 0) ((2⁻¹ : ENNReal) • Measure.dirac 1 + (2⁻¹ : ENNReal) • Measure.dirac (-1)) 0 := by
  have : IsProbabilityMeasure ((2⁻¹ : ENNReal) • Measure.dirac (1 : ℝ) + (2⁻¹ : ENNReal) • Measure.dirac (-1)) :=
    ⟨by simp [ENNReal.inv_two_add_inv_two]⟩
  have at_point : ∀ a : ℝ, Integrable (fun e : ℝ => e) ((2⁻¹ : ENNReal) • Measure.dirac a) := fun a =>
    (integrable_dirac (by simp)).smul_measure (by simp)
  rw [selection_alone_lowers_later_returns _ _ (integrable_dirac (by simp)) ((at_point 1).add_measure (at_point (-1)))
    (by rw [integral_add_measure (at_point 1) (at_point (-1))]; simp)]
  simp

section Falls

variable (effects noise : Measure ℝ) (bar : ℝ)

theorem average_add {f g : ℝ × ℝ → ℝ} (hf : Integrable f (effects.prod noise)) (hg : Integrable g (effects.prod noise)) :
    average effects noise bar (fun x => f x + g x) = average effects noise bar f + average effects noise bar g := by
  rw [average, integral_add hf.integrableOn hg.integrableOn, add_div]; rfl

theorem average_sub {f g : ℝ × ℝ → ℝ} (hf : Integrable f (effects.prod noise)) (hg : Integrable g (effects.prod noise)) :
    average effects noise bar (fun x => f x - g x) = average effects noise bar f - average effects noise bar g := by
  rw [average, integral_sub hf.integrableOn hg.integrableOn, sub_div]; rfl

variable [IsProbabilityMeasure effects] [IsProbabilityMeasure noise] {early before learned after : ℝ × ℝ → ℝ}

/-- **What the first fall says about luck.** Between the sample and the publication a signal earns `t - early - before`: `early` is what
traders who knew the draft took away, `before` what the calendar did to it, for example cheaper trading. Both may depend on the
effect and on the published estimate. The first fall is the luck of the selected signals plus these two, so it is the upper bound of
the paper if and only if the two together did not raise the average return. -/
theorem first_fall_bounds_the_bias (effects_integrable : Integrable (fun t => t) effects) (noise_integrable : Integrable (fun e => e) noise)
    (early_int : Integrable early (effects.prod noise)) (before_int : Integrable before (effects.prod noise)) :
    let ofPublished := average effects noise bar
    let firstFall := averageInSample effects noise bar - ofPublished fun x => x.1 - early x - before x
    firstFall = selectionBias effects noise bar + ofPublished early + ofPublished before
      ∧ (selectionBias effects noise bar ≤ firstFall ↔ 0 ≤ ofPublished early + ofPublished before) := by
  have first : Integrable (fun x : ℝ × ℝ => x.1) (effects.prod noise) := effects_integrable.comp_fst noise
  have second : Integrable (fun x : ℝ × ℝ => x.2) (effects.prod noise) := noise_integrable.comp_snd effects
  have sum : averageInSample effects noise bar - average effects noise bar (fun x => x.1 - early x - before x)
      = selectionBias effects noise bar + average effects noise bar early + average effects noise bar before := by
    rw [averageInSample, average_add _ _ _ first second, average_sub _ _ _ (f := fun x => x.1 - early x) (first.sub early_int) before_int,
      average_sub _ _ _ first early_int, selectionBias]
    ring
  refine ⟨sum, ?_⟩
  simp only [sum]
  constructor <;> intro h <;> linarith

/-- **What the extra fall says about readers.** After publication a signal earns `t - early - learned - after`: `learned` is what readers of
the paper took away, `after` what the calendar has done to it by then; `early` stays as it was.
(1) The luck of the sample is gone from both stages, so the extra fall contains none. But it is what readers took if and only if the
calendar had taken just as much before publication as after it.
(2) Take off `stillSampled`, the fall in the same months of signals that are still inside their own samples and so keep their luck. This
removes the calendar if and only if it did the same to both groups, and what then remains of the fall since the sample still contains
the luck. (Signals that wait for publication have lost theirs; the regression of the study gives them a coefficient of their own.) -/
theorem extra_fall_is_learned_iff (effects_integrable : Integrable (fun t => t) effects) (noise_integrable : Integrable (fun e => e) noise)
    (early_int : Integrable early (effects.prod noise)) (before_int : Integrable before (effects.prod noise))
    (learned_int : Integrable learned (effects.prod noise)) (after_int : Integrable after (effects.prod noise)) (stillSampled : ℝ) :
    let ofPublished := average effects noise bar
    let beforePublication := ofPublished fun x => x.1 - early x - before x
    let afterPublication := ofPublished fun x => x.1 - early x - learned x - after x
    (beforePublication - afterPublication = ofPublished learned ↔ ofPublished after = ofPublished before)
      ∧ (averageInSample effects noise bar - afterPublication - stillSampled
          = selectionBias effects noise bar + ofPublished early + ofPublished learned ↔ ofPublished after = stillSampled) := by
  have first : Integrable (fun x : ℝ × ℝ => x.1) (effects.prod noise) := effects_integrable.comp_fst noise
  have second : Integrable (fun x : ℝ × ℝ => x.2) (effects.prod noise) := noise_integrable.comp_snd effects
  intro ofPublished beforePublication afterPublication
  have a : beforePublication = averageLater effects noise bar - ofPublished early - ofPublished before := by
    simp only [beforePublication, ofPublished, averageLater]
    rw [average_sub _ _ _ (f := fun x => x.1 - early x) (first.sub early_int) before_int, average_sub _ _ _ first early_int]
  have b : afterPublication = averageLater effects noise bar - ofPublished early - ofPublished learned - ofPublished after := by
    simp only [afterPublication, ofPublished, averageLater]
    rw [average_sub _ _ _ (f := fun x => x.1 - early x - learned x) ((first.sub early_int).sub learned_int) after_int,
      average_sub _ _ _ (f := fun x => x.1 - early x) (first.sub early_int) learned_int, average_sub _ _ _ first early_int]
  have c : averageInSample effects noise bar = averageLater effects noise bar + selectionBias effects noise bar :=
    average_add _ _ _ first second
  rw [a, b, c]
  constructor <;> constructor <;> intro h <;> linarith

end Falls

end PublicationDecay
