import { useState, useMemo } from 'react'
import { useNavigate } from 'react-router-dom'
import MoodInput from '../components/MoodInput'
import Filters from '../components/Filters'
import { getRecommendations } from '../api/musicApi'
import { detectMood } from '../utils/moodDetection'

/**
 * Home — landing page where users describe their mood,
 * set genre/language filters, and request recommendations.
 */
function Home() {
  const navigate = useNavigate()

  const [moodText, setMoodText] = useState('')
  const [selectedCategories, setSelectedCategories] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)

  const detectedMood = useMemo(() => detectMood(moodText), [moodText])

  const handleGetRecommendations = async () => {
    if (!moodText.trim()) {
      setError('Please describe how you\'re feeling before getting recommendations.')
      return
    }

    setError(null)
    setIsLoading(true)

    try {
      const { songs } = await getRecommendations({
        moodText,
        selectedCategories,
      })

      navigate('/recommendations', {
        state: {
          songs,
          moodText,
          detectedMood,
          selectedCategories,
        },
      })
    } catch (err) {
      const message =
        err.response?.data?.detail ||
        err.response?.data?.message ||
        err.message ||
        'Could not reach the recommendation server. Make sure the backend is running.'
      setError(message)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="page-wrapper">
      {/* Decorative floating gradients */}
      <div className="gradient-orb gradient-orb--violet" aria-hidden="true" />
      <div className="gradient-orb gradient-orb--cyan" aria-hidden="true" />
      <div className="gradient-orb gradient-orb--purple" aria-hidden="true" />

      <div className="page-content">
        {/* Hero heading */}
        <header className="mb-10 text-center md:mb-14">
          <p className="mb-3 text-sm font-semibold uppercase tracking-[0.2em] text-accent-violet">
            Emotion-Based Music
          </p>
          <h1 className="bg-gradient-to-r from-white via-purple-200 to-cyan-300 bg-clip-text text-4xl font-bold leading-tight text-transparent md:text-5xl lg:text-6xl">
            Music that feels like you
          </h1>
          <p className="mx-auto mt-4 max-w-xl text-base text-text-muted md:text-lg">
            Share what&apos;s in your heart. We&apos;ll curate a playlist that matches your
            emotional wavelength — mood by mood, beat by beat.
          </p>
        </header>

        <div className="flex flex-col gap-6">
          <MoodInput moodText={moodText} onMoodTextChange={setMoodText} />
          <Filters
            selectedCategories={selectedCategories}
            onCategoriesChange={setSelectedCategories}
          />

          {/* Error state */}
          {error && (
            <div
              className="rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300"
              role="alert"
            >
              {error}
            </div>
          )}

          {/* CTA */}
          <div className="flex justify-center pt-2">
            <button
              type="button"
              className="btn-primary min-w-[220px]"
              onClick={handleGetRecommendations}
              disabled={isLoading}
            >
              {isLoading ? (
                <>
                  <span className="spinner" style={{ width: '1.25rem', height: '1.25rem', borderWidth: '2px' }} />
                  Finding your vibe...
                </>
              ) : (
                <>
                  <span aria-hidden="true">🎧</span>
                  Get Recommendations
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Home
