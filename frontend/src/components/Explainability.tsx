import { useEffect, useState } from 'react'
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

interface FeatureImportance {
  model_version: string
  sample_size: number
  features: {
    feature: string
    importance: number
  }[]
}

function Explainability() {
  const [data, setData] = useState<FeatureImportance | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    fetch('/api/model/importance', {
      signal: controller.signal,
    })
      .then((response) => {
        if (!response.ok) {
          throw new Error('Unable to load feature importance')
        }
        return response.json()
      })
      .then(setData)
      .catch(() => {
        if (!controller.signal.aborted) {
          setError('Unable to load explainability data')
        }
      })

    return () => controller.abort()
  }, [])

  if (error) return <p className="text-red-600">{error}</p>
  if (!data) return <p>Loading feature importance...</p>

  return (
    <section className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">

      <h3 className="text-xl font-semibold">
        Explainable AI
      </h3>

      <p className="text-sm text-slate-500 mt-1">
        Model V{data.model_version} |
        {' '}{data.sample_size} sampled historical assessments
      </p>

      <h4 className="font-semibold mt-6 mb-4">
        Global Feature Importance
      </h4>

      <ResponsiveContainer width="100%" height={420}>
        <BarChart
          data={data.features}
          layout="vertical"
          margin={{ right: 20 }}
        >
          <CartesianGrid strokeDasharray="3 3" />

          <XAxis type="number" />

          <YAxis
            type="category"
            dataKey="feature"
            width={125}
          />

          <Tooltip />

          <Bar
            dataKey="importance"
            name="Mean Absolute SHAP"
            fill="#2563eb"
            radius={[0, 4, 4, 0]}
          />
        </BarChart>
      </ResponsiveContainer>

      <p className="text-xs text-slate-500 mt-4">
        SHAP importance measures feature influence on the
        raw model output, not causal relationships.
      </p>

    </section>
  )
}

export default Explainability