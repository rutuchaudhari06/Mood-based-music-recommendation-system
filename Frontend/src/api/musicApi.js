import axios from 'axios'

/**
 * Centralized API layer for all music recommendation requests.
 * Connects to the FastAPI backend at localhost:8000.
 */

const API_BASE_URL = 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 15000,
})

/**
 * Fetch song recommendations based on mood text and user filters.
 *
 * @param {{ moodText: string, selectedGenres: string[], selectedLanguages: string[] }} payload
 * @returns {Promise<{ songs: Array<{ title: string, artist: string, genre: string, language: string, moodTag: string, albumCover?: string }> }>}
 */
export async function getRecommendations({ moodText, selectedCategories }) {
  const response = await apiClient.post('/recommend', {
    moodText,
    selectedCategories,
  })

  const data = response.data

  // Support both { songs: [...] } and a raw array response from the backend
  if (Array.isArray(data)) {
    return { songs: data }
  }

  return {
    songs: data.songs ?? data.recommendations ?? [],
  }
}

/**
 * Submit user feedback (like/dislike) for a song.
 *
 * @param {{ songId: number, action: 'like' | 'dislike', userId?: number }} payload
 * @returns {Promise<{ success: boolean, message: string }>}
 */
export async function submitFeedback({ songId, action, userId = 1 }) {
  const response = await apiClient.post('/feedback', {
    user_id: userId,
    song_id: songId,
    action,
  })
  return response.data
}

export default apiClient
