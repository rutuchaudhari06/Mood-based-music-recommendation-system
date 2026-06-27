import { CATEGORIES } from '../constants/filters'

/**
 * Filters — multi-select music categories.
 * Users can pick any combination before requesting recommendations.
 */
function Filters({ selectedCategories, onCategoriesChange }) {
  const toggleItem = (list, item, onChange) => {
    if (list.includes(item)) {
      onChange(list.filter((i) => i !== item))
    } else {
      onChange([...list, item])
    }
  }

  return (
    <section className="glass-panel p-6 md:p-8">
      <p className="section-label">Fine-tune your vibe</p>
      <h2 className="mb-6 text-xl font-semibold text-white md:text-2xl">
        Music Categories
      </h2>

      <div className="flex flex-wrap gap-2">
        {CATEGORIES.map((category) => {
          const isActive = selectedCategories.includes(category)
          return (
            <label
              key={category}
              className={`filter-pill ${isActive ? 'filter-pill--active' : ''}`}
            >
              <input
                type="checkbox"
                checked={isActive}
                onChange={() => toggleItem(selectedCategories, category, onCategoriesChange)}
              />
              {category}
            </label>
          )
        })}
      </div>
    </section>
  )
}

export default Filters
