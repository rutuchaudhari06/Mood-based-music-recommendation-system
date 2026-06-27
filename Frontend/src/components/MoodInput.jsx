import { useMemo } from 'react'
import { detectMood } from '../utils/moodDetection'

/**
 * MoodInput — textarea for emotional expression + live mood preview chip.
 * Encourages users to describe feelings in natural language.
 */
function MoodInput({ moodText, onMoodTextChange }) {
  const detectedMood = useMemo(() => detectMood(moodText), [moodText])
  const hasText = moodText.trim().length > 0

  return (
    <section className="glass-panel p-6 md:p-8">
      <p className="section-label">How are you feeling?</p>
      <h2 className="mb-2 text-xl font-semibold text-white md:text-2xl">
        Tell us what&apos;s on your mind
      </h2>
      <p className="mb-5 text-sm text-text-muted">
        Pour your heart out — the more you share, the better we can match your vibe.
      </p>

      <textarea
        className="mood-textarea"
        value={moodText}
        onChange={(e) => onMoodTextChange(e.target.value)}
        placeholder="Describe your mood... I'm feeling stressed after college but want something uplifting."
        aria-label="Describe your mood"
      />

      {/* Live mood preview — frontend-only visualization */}
      {hasText && detectedMood && (
        <div className="mt-5 flex flex-wrap items-center gap-3">
          <span className="text-xs font-medium uppercase tracking-wider text-text-muted">
            Mood preview
          </span>
          <span className="mood-chip">
            <span aria-hidden="true">{detectedMood.emoji}</span>
            {detectedMood.label}
          </span>
        </div>
      )}

      {!hasText && (
        <p className="mt-4 text-xs text-text-muted/60 italic">
          ✨ Start typing to see your mood come alive...
        </p>
      )}
    </section>
  )
}

export default MoodInput
