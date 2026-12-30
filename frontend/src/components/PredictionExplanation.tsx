import { useEffect, useState } from 'react'
import {
  BarChart,
  Bar,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
} from 'recharts'

interface Explanation {
  assessment_id: number
  model_version: string
  base_raw_score: number
  raw_default_score: number
  calibrated_default_score: number
  contributions: {
    feature: string
    contribution: number
  }[]
}

function PredictionExplanation({
  assessmentId,
}: {
  assessmentId: number
}) {
  const [data, setData] = useState<Explanation | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    fetch(`/api/assessments/${assessmentId}/explanation`, {
      signal: controller.signal,
    })
      .then((response) => {
        if (!response.ok) {
          throw new Error('Unable to load explanation')
        }
        return response.json()
      })
      .then(setData)
      .catch(() => {
        if (!controller.signal.aborted) {
          setError('Unable to explain this assessment')
        }
      })

    return () => controller.abort()
  }, [assessmentId])

  if (error) return <p className="text-red-600 mt-4">{error}</p>
  if (!data) return <p className="mt-4">Calculating SHAP values...</p>

  const chartData = data.contributions.map((item) => ({
    feature: item.feature,
    contribution: Number((item.contribution * 100).toFixed(3)),
  }))

  return (
    <section className="mt-6 border border-slate-200 rounded-xl p-6">

      <h3 className="text-xl font-semibold">
        Explanation — Assessment #{data.assessment_id}
      </h3>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 my-6">
        {[
          ['Base Raw Score', data.base_raw_score],
          ['Raw Default Score', data.raw_default_score],
          ['Calibrated Default Score', data.calibrated_default_score],
        ].map(([label, value]) => (
          <div key={label} className="bg-slate-50 rounded-lg p-4">
            <p className="text-sm text-slate-500">{label}</p>
            <p className="text-2xl font-bold">
              {(Number(value) * 100).toFixed(2)}%
            </p>
          </div>
        ))}
      </div>

      <ResponsiveContainer width="100%" height={420}>
        <BarChart data={chartData} layout="vertical">
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis type="number" unit=" pp" />
          <YAxis
            type="category"
            dataKey="feature"
            width={125}
          />
          <ReferenceLine x={0} stroke="#64748b" />
          <Tooltip />

          <Bar dataKey="contribution" name="SHAP Contribution">
            {chartData.map((entry) => (
              <Cell
                key={entry.feature}
                fill={
                  entry.contribution >= 0
                    ? '#dc2626'
                    : '#16a34a'
                }
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>

      <p className="text-sm text-slate-500 mt-4">
        Red features increase the raw default score.
        Green features decrease it.
        Contributions are measured in percentage points (pp)
        before probability calibration.
      </p>

    </section>
  )
}

export default PredictionExplanation