import { useState } from 'react'
import { submitFeedback } from '../api/musicApi'

// Convert DB vibe keys like "heartbreak_healing" → "Heartbreak Healing"
function formatMoodTag(tag) {
  if (!tag) return null
  return tag
    .split('_')
    .map(word => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ')
}

function PlayIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
      <path d="M8 5v14l11-7z" />
    </svg>
  )
}

function MusicNoteIcon() {
  return (
    <svg
      width="48"
      height="48"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.5"
      className="text-white/30"
      aria-hidden="true"
    >
      <path d="M9 18V5l12-2v13" />
      <circle cx="6" cy="18" r="3" />
      <circle cx="18" cy="16" r="3" />
    </svg>
  )
}

function SongCard({ song }) {
  const { id, title, artist, category, moodTag, albumCover, spotify_url } = song

  const [feedback, setFeedback] = useState(() => {
    const cached = localStorage.getItem(`music-rec-feedback-${id}`)
    if (cached === 'like' || cached === 'dislike') return cached
    return song.feedback || null
  })

  const handleLike = async () => {
    if (feedback === 'like') return
    setFeedback('like')
    localStorage.setItem(`music-rec-feedback-${id}`, 'like')
    try {
      await submitFeedback({ songId: id, action: 'like' })
    } catch (err) {
      console.error('Failed to submit like feedback:', err)
    }
  }

  const handleDislike = async () => {
    if (feedback === 'dislike') return
    setFeedback('dislike')
    localStorage.setItem(`music-rec-feedback-${id}`, 'dislike')
    try {
      await submitFeedback({ songId: id, action: 'dislike' })
    } catch (err) {
      console.error('Failed to submit dislike feedback:', err)
    }
  }

  // Use actual Spotify URL from DB, fall back to search only if missing
  const spotifyHref = spotify_url
    ? spotify_url
    : `https://open.spotify.com/search/${encodeURIComponent(`${artist} ${title}`)}`

  const formattedMood = formatMoodTag(moodTag)

  return (
    <article
      className={`song-card ${feedback === 'like' ? 'song-card--liked' : ''} ${feedback === 'dislike' ? 'song-card--disliked' : ''}`}
    >
      {/* Album cover */}
      <div className="song-card__cover">
        {albumCover ? (
          <img
            src={albumCover}
            alt={`${title} album cover`}
            className="h-full w-full object-cover"
          />
        ) : (
          <MusicNoteIcon />
        )}
        <button
          type="button"
          className="song-card__play-btn"
          aria-label={`Play ${title} by ${artist}`}
        >
          <PlayIcon />
        </button>
      </div>

      {/* Track metadata */}
      <div className="p-4 pb-3">
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0">
            <h3 className="truncate text-base font-semibold text-white">{title}</h3>
            <p className="mt-0.5 truncate text-sm text-text-muted">{artist}</p>
          </div>
          
            <a
            href={spotifyHref}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1 rounded-lg bg-[#1DB954]/10 hover:bg-[#1DB954]/20 border border-[#1DB954]/30 px-2.5 py-1 text-xs font-semibold text-[#1DB954] transition-all hover:scale-105 duration-200"
            style={{ flexShrink: 0 }}
          >
            <span>🎧</span> Spotify
          </a>
        </div>

        <div className="mt-3 flex flex-wrap gap-1.5">
          <span className="tag-badge">{category}</span>
          {/* Only show moodTag if it's different from what the user would expect —
              or remove this line entirely if you don't want per-song mood tags */}
          {formattedMood && (
            <span className="tag-badge tag-badge--cyan">{formattedMood}</span>
          )}
        </div>
      </div>

      {/* Feedback */}
      <div className="song-card__feedback">
        <p className="song-card__feedback-title">
          {feedback === null ? 'Personalize recommendations' : 'Personalization tuning'}
        </p>
        <div className="song-card__feedback-buttons">
          <button
            type="button"
            className={`song-card__feedback-btn song-card__feedback-btn--like ${feedback === 'like' ? 'is-active' : ''}`}
            onClick={handleLike}
            aria-label="Like this song"
          >
            ❤️ Like Song
          </button>
          <button
            type="button"
            className={`song-card__feedback-btn song-card__feedback-btn--dislike ${feedback === 'dislike' ? 'is-active' : ''}`}
            onClick={handleDislike}
            aria-label="Dislike this song"
          >
            🚫 Not For Me
          </button>
        </div>

        {feedback === 'like' && (
          <p className="song-card__feedback-msg song-card__feedback-msg--like">
            We&apos;ll recommend more songs like this.
          </p>
        )}
        {feedback === 'dislike' && (
          <p className="song-card__feedback-msg song-card__feedback-msg--dislike">
            We&apos;ll avoid similar recommendations.
          </p>
        )}
      </div>
    </article>
  )
}

export default SongCard