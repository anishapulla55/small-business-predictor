import { useEffect, useState } from 'react'
import { Activity, Landmark } from 'lucide-react'
import LoanForm from './components/LoanForm'
import AssessmentHistory from './components/AssessmentHistory'
import ModelPerformance from './components/ModelPerformance'
import Explainability from './components/Explainability'

function App() {
  const [status, setStatus] = useState('Checking...')
  const [historyVersion, setHistoryVersion] = useState(0)

  useEffect(() => {
    fetch('/api/health')
      .then((response) => {
        if (!response.ok) throw new Error('Connection failed')
        return response.json()
      })
      .then((data) => {
        setStatus(data.model_loaded ? 'Online' : 'Offline')
      })
      .catch(() => setStatus('Offline'))
  }, [])

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">

      <header className="bg-slate-950 text-white px-8 py-5 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Landmark size={28} />
          <h1 className="text-xl font-semibold">
            Loan Intelligence
          </h1>
        </div>

        <div className="flex items-center gap-2 text-sm">
          <Activity size={18} />
          <span className={
            status === 'Online'
              ? 'text-green-400'
              : 'text-amber-400'
          }>
            ML Engine: {status}
          </span>
        </div>
      </header>

      <main className="max-w-7xl mx-auto p-8">
        <h2 className="text-3xl font-bold">
          Loan Risk Analytics
        </h2>

        <div className="mt-8">
          <ModelPerformance />
        </div>

        <div className="mt-8">
          <Explainability />
        </div>
        
        <p className="text-slate-500 mt-2">
          Machine learning assessment of historical loan outcomes.
        </p>

        <div className="mt-8">
          <AssessmentHistory key={historyVersion} />
        </div>
      </main>

      <div className="mt-8">
        <LoanForm
          onAssessmentComplete={() =>
            setHistoryVersion((previous) => previous + 1)
          }
        />
      </div>

    </div>
  )
}

export default App