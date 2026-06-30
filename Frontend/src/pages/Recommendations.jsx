import { Link, useLocation, useNavigate } from 'react-router-dom'
import RecommendationList from '../components/RecommendationList'

/**
 * Recommendations — displays fetched songs in a responsive grid.
 * Handles loading, empty, and error states via router location state.
 */
function Recommendations() {
  const location = useLocation()
  const navigate = useNavigate()

  const { songs = [], moodText = '', detectedMood = null, predictedVibe = null } = location.state ?? {}


  // Empty state — user landed here without going through Home
  if (!location.state) {
    return (
      <div className="page-wrapper">
        <div className="gradient-orb gradient-orb--violet" aria-hidden="true" />
        <div className="gradient-orb gradient-orb--cyan" aria-hidden="true" />

        <div className="page-content">
          <div className="glass-panel state-panel">
            <div className="state-panel__icon" aria-hidden="true">
              🎵
            </div>
            <h2 className="state-panel__title">No recommendations yet</h2>
            <p className="state-panel__text">
              Head back home, tell us how you&apos;re feeling, and we&apos;ll build a playlist
              just for you.
            </p>
            <Link to="/" className="btn-primary">
              Describe your mood
            </Link>
          </div>
        </div>
      </div>
    )
  }

  // Empty results from backend
  if (!songs.length) {
    return (
      <div className="page-wrapper">
        <div className="gradient-orb gradient-orb--violet" aria-hidden="true" />
        <div className="gradient-orb gradient-orb--purple" aria-hidden="true" />

        <div className="page-content">
          <button type="button" className="btn-secondary mb-6" onClick={() => navigate('/')}>
            ← Back to Home
          </button>

          <div className="glass-panel state-panel">
            <div className="state-panel__icon" aria-hidden="true">
              🔍
            </div>
            <h2 className="state-panel__title">No songs found</h2>
            <p className="state-panel__text">
              We couldn&apos;t find tracks matching your mood and filters. Try adjusting your
              categories or describing your feelings differently.
            </p>
            <Link to="/" className="btn-primary">
              Try again
            </Link>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="page-wrapper">
      <div className="gradient-orb gradient-orb--violet" aria-hidden="true" />
      <div className="gradient-orb gradient-orb--cyan" aria-hidden="true" />
      <div className="gradient-orb gradient-orb--purple" aria-hidden="true" />

      <div className="page-content max-w-6xl">
        <button type="button" className="btn-secondary mb-6" onClick={() => navigate('/')}>
          ← Back to Home
        </button>

        {/* Results header with mood context */}
        <header className="mb-8">
          <p className="section-label">Your playlist</p>
          <h1 className="text-3xl font-bold text-white md:text-4xl">
            Curated for your mood
          </h1>

          {(predictedVibe || detectedMood) && (
  <div className="mt-4 flex flex-wrap items-center gap-3">
    <span className="mood-chip">
      {predictedVibe ? (
        // Backend vibe — format "romantic_yearning" → "Romantic Yearning"
        <>
          <span aria-hidden="true">🎯</span>
          {predictedVibe
            .split('_')
            .map(w => w.charAt(0).toUpperCase() + w.slice(1))
            .join(' ')}
        </>
      ) : (
        // Frontend fallback
        <>
          <span aria-hidden="true">{detectedMood.emoji}</span>
          {detectedMood.label}
        </>
      )}
    </span>
    {moodText && (
      <p className="max-w-lg truncate text-sm italic text-text-muted">
        &ldquo;{moodText}&rdquo;
      </p>
    )}
  </div>
)}

          <p className="mt-3 text-sm text-text-muted">
            {songs.length} track{songs.length !== 1 ? 's' : ''} picked for you
          </p>
        </header>

        <RecommendationList songs={songs} />
      </div>
    </div>
  )
}

export default Recommendations
