import { useNavigate } from 'react-router-dom'

export default function Navbar() {
  const navigate = useNavigate()

  return (
    <header className="navbar">

      <div
        className="navbar-brand"
        onClick={() => navigate('/')}
      >
        AI Workshop
      </div>

      <nav className="navbar-links">
        <button
          type="button"
          onClick={() => navigate('/academy')}
        >
          Academy
        </button>
      </nav>

      <div className="navbar-right">
        <button type="button" disabled>
          Settings
        </button>
      </div>

    </header>
  )
}