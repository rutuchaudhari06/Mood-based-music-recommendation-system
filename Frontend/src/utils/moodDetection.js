/**
 * Demo mood definitions with keyword triggers for frontend-only detection.
 */
const MOOD_DEFINITIONS = [
  {
    id: 'romantic',
    emoji: '💌',
    label: 'Romantic Yearning',
    keywords: ['love', 'romantic', 'crush', 'longing', 'miss', 'heart', 'date', 'valentine'],
  },
  {
    id: 'late-night',
    emoji: '🌙',
    label: 'Late Night Feels',
    keywords: ['night', 'late', 'insomnia', '3am', 'midnight', 'sleep', 'dark', 'lonely night'],
  },
  {
    id: 'main-character',
    emoji: '🔥',
    label: 'Main Character Energy',
    keywords: ['confident', 'power', 'boss', 'main character', 'unstoppable', 'slay', 'energy', 'hype'],
  },
  {
    id: 'heartbreak',
    emoji: '💔',
    label: 'Heartbreak & Healing',
    keywords: ['heartbreak', 'breakup', 'sad', 'healing', 'lost', 'cry', 'hurt', 'over', 'goodbye'],
  },
  {
    id: 'escapism',
    emoji: '☁️',
    label: 'Escapism / Daydreaming',
    keywords: ['dream', 'escape', 'daydream', 'fantasy', 'float', 'cloud', 'imagine', 'wander'],
  },
  {
    id: 'chaotic',
    emoji: '⚡',
    label: 'Chaotic Energy',
    keywords: ['chaotic', 'crazy', 'wild', 'party', 'rage', 'frenzy', 'messy', 'adrenaline'],
  },
]

const DEFAULT_MOOD = {
  emoji: '🎵',
  label: 'Express Yourself',
}

/**
 * Simple keyword-based mood detection for demo visualization.
 */
export function detectMood(text) {
  if (!text.trim()) return null

  const normalized = text.toLowerCase()
  let bestMatch = null
  let bestScore = 0

  for (const mood of MOOD_DEFINITIONS) {
    const score = mood.keywords.reduce(
      (acc, keyword) => (normalized.includes(keyword) ? acc + 1 : acc),
      0,
    )
    if (score > bestScore) {
      bestScore = score
      bestMatch = mood
    }
  }

  if (bestMatch) {
    return { emoji: bestMatch.emoji, label: bestMatch.label }
  }

  return DEFAULT_MOOD
}
