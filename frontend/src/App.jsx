import { useEffect, useState } from 'react'
import { fetchGenres, fetchRecommendations } from './api.js'

// The questionnaire for user story 1: three questions, then a shortlist.
// Each option carries a short gloss, so the buyer learns what they are choosing between while they choose it rather than afterwards.

const HANDEDNESS = [
  { value: 'right', label: 'Right-handed',
    gloss: 'You fret with your left hand and strum with your right.' },
  { value: 'left', label: 'Left-handed',
    gloss: 'You fret with your right hand and strum with your left.' },
]

const GENRE_LABELS = {
  metal: ['Metal', 'High-output pickups and a neck that holds low tunings.'],
  rock: ['Rock', 'The all-round setup: handles most styles at a push.'],
  blues: ['Blues', 'Warmer, lower-output pickups for a softer attack.'],
  indie: ['Indie and pop', 'Bright, clean tones; comfort matters more than power.'],
  jazz: ['Jazz', 'Smooth, round tone with little distortion.'],
  country: ['Country & Bluegrass', 'Sharp, snappy attack and clear note separation.'],
  funk: ['Funk & R&B/Soul', 'Bring, low-output single coil to deliver a sharp, cutting, and scratchy rhythm tone.'],
  raggae: ['Raggae', 'Clean single-coils or P90 pickups rolled slightly back on tone to give a short, percussive, woody chop.'],
  

//  • Rock: Medium-output humbuckers or punchy single-coils loaded into a versatile guitar for a balanced, crunchy bite.
//	• Metal: High-output active pickups and extended-scale necks designed to retain clarity in heavy, low-register tunings.
//	• Blues: Low-to-medium output single-coils or vintage humbuckers that emphasize touch-sensitive dynamics and warm string bending.
//	• Jazz: Warm, low-output neck humbuckers on a thick hollow-body guitar strung with heavy-gauge flatwound strings.
//	• Country & Bluegrass: Bright, twangy bridge single-coils for electric picking, or loud, resonant dreadnought acoustics for acoustic projection.
//	• Folk & Acoustic: Balanced, mid-sized acoustic bodies (like an Auditorium) that blend vocal frequencies with crisp, natural string detail.
//	• Classical: Nylon strings on a wide, flat fretboard with no electronics, relying entirely on the acoustic wood resonance.
//	• Flamenco: Lightweight cypress wood bodies with low string action designed for a bright, percussive, and snappy attack.
//  • Funk & R&B/Soul: Bright, low-output single-coils (especially the middle positions) to deliver a sharp, cutting, and scratchy rhythm tone.
//	• Reggae: Clean single-coils or bright P90 pickups rolled slightly back on tone to give a short, percussive, woody chop.
//  • Pop: Ultra-clean, modern single-coils or split-coil humbuckers engineered for a polished, pristine sound that fits perfectly in a mix.

}

// date format changes 
const formatDate = (iso) =>
  new Date(iso).toLocaleDateString('en-IE', { day: 'numeric', month: 'short', year: 'numeric' })

const money = (amount, currency = 'EUR') =>
  new Intl.NumberFormat('en-IE', {
    style: 'currency', currency, maximumFractionDigits: 0,
  }).format(amount)

export default function App() {
  const [genres, setGenres] = useState([])
  const [handedness, setHandedness] = useState('right')
  const [budget, setBudget] = useState(500)
  const [chosen, setChosen] = useState([])
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  // The genre options come from the catalogue, so the questionnaire can never offer a style no guitar has been rated for.

  useEffect(() => {
    fetchGenres()
      .then((data) => setGenres(data.genres))
      .catch((err) => setError(err.message))
  }, [])

  function toggleGenre(code) {
    setChosen((current) =>
      current.includes(code)
        ? current.filter((c) => c !== code)
        : [...current, code],
    )
  }

  async function onSubmit(event) {
    event.preventDefault()
    setLoading(true)
    setError(null)
    try {
      setResult(await fetchRecommendations({
        budget_max: Number(budget),
        handedness,
        country_code: 'IE',
        string_count: 6,
        genres: chosen,
      }))
    } catch (err) {
      setError(err.message)
      setResult(null)
    } finally {
      setLoading(false)
    }
  }
  
  return (
    <main>
      <header>
        <h1>Zuitr</h1>
        <p className="tagline">
          3 Questions for your new guitar
        </p>
      </header>

      <div className="layout">
        <aside className="panel">
          <form onSubmit={onSubmit}>

          <fieldset>
              <legend>Which hand do you play with?</legend>
              <p className="help">
                The neck is built one way round. A left-handed player cannot use a
                right-handed guitar.
              </p>
              <div className="options">
                {HANDEDNESS.map((option) => (
                  <label
                    key={option.value}
                    className={handedness === option.value ? 'option chosen' : 'option'}
                  >
                    <input
                      type="radio"
                      name="handedness"
                      value={option.value}
                      checked={handedness === option.value}
                      onChange={() => setHandedness(option.value)}
                    />
                    <span className="option-label">{option.label}</span>
                    <span className="option-gloss">{option.gloss}</span>
                  </label>
                ))}
              </div>
            </fieldset>

            <fieldset>
              <legend>What is the most you want to spend?</legend>
              <p className="help">
                We only show guitars at or below this, at the shop price in your country.
              </p>
              <div className="budget">
                <input
                  id="budget"
                  type="range"
                  min="100"
                  max="2000"
                  step="10"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                />
                <output>{money(budget)}</output>
              </div>
            </fieldset>

            <fieldset>
              <legend>What do you mostly want to play?</legend>
              <p className="help">
                Pick as many as you like. This decides which guitars come top, not
                which ones are shown.
              </p>
              <div className="options">
                {genres.map((code) => {
                  const [label, gloss] = GENRE_LABELS[code] ?? [code, '']
                  return (
                    <label
                      key={code}
                      className={chosen.includes(code) ? 'option chosen' : 'option'}
                    >
                      <input
                        type="checkbox"
                        checked={chosen.includes(code)}
                        onChange={() => toggleGenre(code)}
                      />
                      <span className="option-label">{label}</span>
                      <span className="option-gloss">{gloss}</span>
                    </label>
                  )
                })}
              </div>
            </fieldset>

            <button type="submit" disabled={loading}>
              {loading ? 'Looking…' : 'Show me guitars'}
            </button>
          </form>
        </aside>

        <section className="answers" aria-live="polite">
          {error && <p className="error" role="alert">{error}</p>}
          {!error && !result && <EmptyState />}
          {result && <Results result={result} />}
        </section>
      </div>
    </main>
  )
  
}

function Results({ result }) {
  const { shortlist, near_misses: nearMisses, shortfall_reason: shortfall, stats } = result

  return (
    <div className="results">
      <h2>{shortlist.length > 0 ? 'What we would suggest' : 'Nothing matched everything'}</h2>
      {shortfall && <p className="shortfall">{shortfall}</p>}

      {shortlist.map((guitar, index) => (
        <article key={guitar.guitar_id} className="card">
          <div className="rank">{index + 1}</div>
          <div className="card-body">
            <h3>{guitar.name}</h3>
            <p className="price">
              {money(guitar.price, guitar.currency)} at {guitar.retailer}
              {guitar.price_checked_at && (
                <span className="checked"> · price checked {formatDate(guitar.price_checked_at)}</span>
              )}
            </p>
            <ul className="reasons">
              {guitar.reasons.map((reason) => (
                <li key={reason.code}>{reason.text}</li>
              ))}
            </ul>
            <a href={guitar.product_url} target="_blank" rel="noreferrer noopener">
              View at {guitar.retailer} →
            </a>
          </div>
        </article>
      ))}

      {nearMisses.length > 0 && (
        <>
          <h3 className="near-title">Close, but not quite</h3>
          <ul className="near">
            {nearMisses.map((miss) => (
              <li key={miss.name}>
                <strong>{miss.name}</strong> — {money(miss.price)} ·
                held back by {miss.failed_limit}
              </li>
            ))}
          </ul>
        </>
      )}

      {/* Shown so the behaviour is visible during the demonstration and
          while measuring NFR-1. It would not ship to a real buyer. */}
      <p className="stats">
        {stats.candidates_before_filters} in stock ·
        {' '}{stats.candidates_after_filters} matched your limits ·
        {' '}{stats.duration_ms} ms
      </p>
    </div>
  )
}


function EmptyState() {
  return (
    <div className="empty">
      <h2>Your shortlist will appear here</h2>

      <p>
        Answer the three questions on the left and press <strong>Show me guitars</strong>.
      </p>

    </div>
  )
}