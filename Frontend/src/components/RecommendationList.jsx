import SongCard from './SongCard'

/**
 * RecommendationList — responsive grid of SongCard components.
 * Layout: 1 col (mobile) → 2 cols (tablet) → 3 cols (desktop).
 */

/**
 * @param {{ songs: import('./SongCard').Song[] }} props
 */
function RecommendationList({ songs }) {
  if (!songs.length) return null

  return (
    <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
      {songs.map((song, index) => (
        <SongCard key={`${song.title}-${song.artist}-${index}`} song={song} />
      ))}
    </div>
  )
}

export default RecommendationList
