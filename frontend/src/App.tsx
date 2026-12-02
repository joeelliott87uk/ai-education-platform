import Navbar from './components/navbar'
import AgentPortrait from './components/AgentPortrait'
import MainWindow from './pages/MainWindow'
import Academy from './pages/Academy'
import { Routes, Route } from 'react-router-dom'
import './App.css'

export default function App() {
  return (
    <div className="app">
      <Navbar />

      <div className="app-layout">
        <AgentPortrait />

        <main className="workspace">
          <Routes>
            <Route path="/" element={<MainWindow />} />
            <Route path="/academy" element={<Academy />} />
          </Routes>
        </main>
      </div>
    </div>
  )
}
