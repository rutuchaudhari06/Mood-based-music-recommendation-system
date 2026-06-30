# Frontend Modules & State Management

This document provides a deep-dive analysis of all code files in the **Frontend** project (`Frontend/src/`) and explains the system's state management approach.

---

## 1. Important Frontend Files

### 1.1 `src/main.jsx`
*   **Purpose**: Bootstrapping module. Mounts the React application tree onto the DOM node with ID `root`.
*   **Inputs**:
    *   No function arguments.
    *   Reads `index.html` DOM container `#root`.
*   **Outputs**:
    *   Renders `<App />` inside React `<StrictMode>`.
*   **Which files import it**: None (executed directly by Vite via `index.html` script tag).
*   **Which files it imports**:
    *   `react` (`StrictMode`)
    *   `react-dom/client` (`createRoot`)
    *   `./index.css` (Styles)
    *   `./App.jsx` (Root React Component)

### 1.2 `src/App.jsx`
*   **Purpose**: Manages routing configuration and client-side page registration.
*   **Inputs**: Props (none).
*   **Outputs**: React Router layout trees.
*   **Which files import it**:
    *   `src/main.jsx`
*   **Which files it imports**:
    *   `react-router-dom` (`BrowserRouter`, `Routes`, `Route`)
    *   `./pages/Home.jsx` (Home view)
    *   `./pages/Recommendations.jsx` (Recommendations results view)

### 1.3 `src/api/musicApi.js`
*   **Purpose**: Centralized Axios API configuration and execution module.
*   **Inputs**:
    *   `getRecommendations`: payload object `{ moodText: string, selectedCategories: string[] }`.
    *   `submitFeedback`: payload object `{ songId: number, action: 'like' | 'dislike', userId: number }`.
*   **Outputs**:
    *   `getRecommendations`: Promise resolving to `{ songs: Array<Song> }`.
    *   `submitFeedback`: Promise resolving to `{ success: boolean, message: string }`.
*   **Which files import it**:
    *   `src/pages/Home.jsx`
    *   `src/components/SongCard.jsx`
*   **Which files it imports**:
    *   `axios` (HTTP framework)

### 1.4 `src/constants/filters.js`
*   **Purpose**: Exposes static array constants listing valid categories.
*   **Inputs**: None.
*   **Outputs**: Exports static `CATEGORIES` array.
*   **Which files import it**:
    *   `src/components/Filters.jsx`
*   **Which files it imports**: None.

### 1.5 `src/utils/moodDetection.js`
*   **Purpose**: Performs lightweight regex/keyword scanning on raw text to identify matches for specific mood keywords, providing instant client-side emoji preview chips.
*   **Inputs**:
    *   `detectMood(text: string)`: Raw user input text.
*   **Outputs**:
    *   Returns `{ emoji: string, label: string }` if a mood keyword is matched.
    *   Returns `{ emoji: '🎵', label: 'Express Yourself' }` if no words match.
    *   Returns `null` if the input is empty or contains only whitespace.
*   **Which files import it**:
    *   `src/components/MoodInput.jsx`
    *   `src/pages/Home.jsx`
*   **Which files it imports**: None.

### 1.6 `src/components/MoodInput.jsx`
*   **Purpose**: Textbox container where users describe how they feel. Includes the live preview chip visualizing detected moods.
*   **Inputs**:
    *   Props: `{ moodText: string, onMoodTextChange: (val: string) => void }`.
*   **Outputs**:
    *   Renders a textarea and dynamic warning/status labels.
    *   Triggers `onMoodTextChange` callback when the user types.
*   **Which files import it**:
    *   `src/pages/Home.jsx`
    *   `src/components/MoodInput.jsx`
*   **Which files it imports**:
    *   `react` (`useMemo`)
    *   `../utils/moodDetection.js` (`detectMood`)

### 1.7 `src/components/Filters.jsx`
*   **Purpose**: Multi-select pill array component for category adjustments.
*   **Inputs**:
    *   Props: `{ selectedCategories: string[], onCategoriesChange: (list: string[]) => void }`.
*   **Outputs**:
    *   Renders checkboxes styled as pill labels (`.filter-pill`).
    *   Fires `onCategoriesChange` passing updated category string arrays.
*   **Which files import it**:
    *   `src/pages/Home.jsx`
*   **Which files it imports**:
    *   `../constants/filters.js` (`CATEGORIES` constant)

### 1.8 `src/components/SongCard.jsx`
*   **Purpose**: Displays track info (cover, title, artist, Spotify query URL, tags) and allows liking/disliking the song to personalize recommendations.
*   **Inputs**:
    *   Props: `{ song: Song }`.
*   **Outputs**:
    *   Renders track details.
    *   Fires `/feedback` API calls on like/dislike interactions.
    *   Updates browser `localStorage` variables.
*   **Which files import it**:
    *   `src/components/RecommendationList.jsx`
*   **Which files it imports**:
    *   `react` (`useState`)
    *   `../api/musicApi` (`submitFeedback`)

### 1.9 `src/components/RecommendationList.jsx`
*   **Purpose**: Renders a list of song cards.
*   **Inputs**:
    *   Props: `{ songs: Array<Song> }`.
*   **Outputs**:
    *   Renders a responsive CSS grid of `SongCard` elements.
*   **Which files import it**:
    *   `src/pages/Recommendations.jsx`
*   **Which files it imports**:
    *   `./SongCard.jsx`

### 1.10 `src/pages/Home.jsx`
*   **Purpose**: Coordinates input assembly and makes recommendations requests to the API.
*   **Inputs**: Props (none). Uses local state hooks.
*   **Outputs**:
    *   Renders search configuration panels.
    *   Navigates to `/recommendations` on API resolution, passing search outputs via state.
*   **Which files import it**:
    *   `src/App.jsx`
*   **Which files it imports**:
    *   `react` (`useState`, `useMemo`)
    *   `react-router-dom` (`useNavigate`)
    *   `../components/MoodInput`
    *   `../components/Filters`
    *   `../api/musicApi` (`getRecommendations`)
    *   `../utils/moodDetection` (`detectMood`)

### 1.11 `src/pages/Recommendations.jsx`
*   **Purpose**: Displays recommendation results.
*   **Inputs**:
    *   Props (none).
    *   Reads `location.state` passed by `useNavigate` containing `{ songs, moodText, detectedMood, selectedCategories }`.
*   **Outputs**:
    *   Renders track lists, search keywords, and action back-buttons.
    *   Handles empty state if the user navigates directly to this route without search context.
*   **Which files import it**:
    *   `src/App.jsx`
*   **Which files it imports**:
    *   `react-router-dom` (`Link`, `useLocation`, `useNavigate`)
    *   `../components/RecommendationList`

---

## 2. State Management System

The frontend manages application state through React hooks, page state routing, and browser-level caching:

### 2.1 React Hooks (`useState`)
*   **State Owner**: `Home.jsx` acts as the primary orchestrator. It uses `useState` to maintain:
    *   `moodText` (string): Captures raw keystrokes from the text box.
    *   `selectedCategories` (array of strings): Track checked/active pills.
    *   `isLoading` (boolean): Drives spinner visibility on button requests.
    *   `error` (string | null): Stores boundary error strings.
*   **Updates**: Callbacks are passed down to child components to synchronize states.

### 2.2 Memoized State (`useMemo`)
*   To avoid recalculating client-side regex matches on every component render, both `Home.jsx` and `MoodInput.jsx` wrap the `detectMood` scanner logic in `useMemo` hooks bound to `moodText` changes. This provides efficient live keyword checking.

### 2.3 Route State Routing
*   **Data Passing**: Once `getRecommendations` resolves, the payload is passed to the destination page via React Router's `navigate` parameter:
    ```javascript
    navigate('/recommendations', {
      state: { songs, moodText, detectedMood, selectedCategories }
    })
    ```
*   **Retrieval**: `Recommendations.jsx` consumes this state using the `useLocation()` hook. If the state is empty (meaning the user bookmarked or navigated directly to the results page), the component displays a fallback layout prompting the user to go back and describe their mood.

### 2.4 Browser Storage Caching (`localStorage`)
*   **Purpose**: Ensures the UI matches the database state even after page reloads.
*   **Execution**: Each `SongCard.jsx` initializes its local feedback state by checking `localStorage`:
    ```javascript
    const [feedback, setFeedback] = useState(() => {
      const cached = localStorage.getItem(`music-rec-feedback-${id}`)
      if (cached === 'like' || cached === 'dislike') return cached
      return song.feedback || null
    })
    ```
*   **Interaction Sync**: When a user clicks like/dislike, the choice is immediately saved to `localStorage` (e.g. `music-rec-feedback-12` -> `'like'`) before the background Axios request is dispatched.
