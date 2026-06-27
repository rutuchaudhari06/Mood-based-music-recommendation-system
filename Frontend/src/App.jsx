import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Home from './pages/Home'
import Recommendations from './pages/Recommendations'

/**
 * App — root component with client-side routing.
 * Routes:
 *   /               → Home (mood input + filters)
 *   /recommendations → Results page
 */
function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/recommendations" element={<Recommendations />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
