const MOOD_DEFINITIONS = [
  {
    id: 'romantic',
    emoji: '💌',
    label: 'Romantic Yearning',
    keywords: [
      'love', 'romantic', 'crush', 'longing', 'miss', 'heart', 'date',
      'valentine', 'feelings for', 'thinking about you', 'butterflies',
      'admire', 'adore', 'pine', 'infatuated', 'affection',
    ],
  },
  {
    id: 'late-night',
    emoji: '🌙',
    label: 'Late Night Feels',
    keywords: [
      'night', 'late', 'insomnia', '3am', 'midnight', 'sleep', 'dark',
      'lonely night', 'can\'t sleep', 'awake', 'overthinking', 'restless',
      'quiet', 'silence', 'up all night', 'tired but awake',
    ],
  },
  {
    id: 'main-character',
    emoji: '🔥',
    label: 'Main Character Energy',
    keywords: [
      'confident', 'power', 'boss', 'main character', 'unstoppable', 'slay',
      'energy', 'hype', 'motivated', 'grind', 'gym', 'workout', 'hustle',
      'winning', 'on top', 'focused', 'let\'s go', 'determined', 'goals',
    ],
  },
  {
    id: 'heartbreak',
    emoji: '💔',
    label: 'Heartbreak & Healing',
    keywords: [
      'heartbreak', 'breakup', 'sad', 'healing', 'lost', 'cry', 'hurt',
      'over', 'goodbye', 'tired', 'exhausted', 'drained', 'done', 'empty',
      'numb', 'giving up', 'can\'t take it', 'fed up', 'broken', 'miserable',
      'depressed', 'hopeless', 'low', 'awful', 'terrible', 'hate this',
      'wish it was over', 'not okay', 'struggling', 'pain',
    ],
  },
  {
    id: 'escapism',
    emoji: '☁️',
    label: 'Escapism / Daydreaming',
    keywords: [
      'dream', 'escape', 'daydream', 'fantasy', 'float', 'cloud', 'imagine',
      'wander', 'wish i was', 'somewhere else', 'drift', 'zone out',
      'far away', 'another world', 'lost in thought', 'spacing out',
    ],
  },
  {
    id: 'chaotic',
    emoji: '⚡',
    label: 'Chaotic Energy',
    keywords: [
      'chaotic', 'crazy', 'wild', 'party', 'rage', 'frenzy', 'messy',
      'adrenaline', 'hyper', 'pumped', 'bouncing off walls', 'manic',
      'unhinged', 'screaming', 'losing it', 'can\'t stop', 'too much energy',
    ],
  },
]

const DEFAULT_MOOD = {
  emoji: '🎵',
  label: 'Express Yourself',
}

export function detectMood(text) {
  if (!text || !text.trim()) return null   // null = hide chip entirely

  const normalized = text.toLowerCase()
  let bestMatch = null
  let bestScore = 0

  for (const mood of MOOD_DEFINITIONS) {
    let score = 0
    for (const keyword of mood.keywords) {
      if (normalized.includes(keyword)) {
        // longer keyword phrases get more weight
        score += keyword.includes(' ') ? 2 : 1
      }
    }
    if (score > bestScore) {
      bestScore = score
      bestMatch = mood
    }
  }

  // Only show a detected mood if at least 1 keyword matched
  // Otherwise show the neutral default so the chip is always visible when typing
  if (bestScore > 0 && bestMatch) {
    return { emoji: bestMatch.emoji, label: bestMatch.label }
  }

  // Text was typed but nothing matched — show neutral chip, not null
  return DEFAULT_MOOD
}