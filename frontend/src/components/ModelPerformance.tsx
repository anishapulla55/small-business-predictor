import { useEffect, useState } from 'react'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts'

interface ModelMetrics {
  model_version: string
  test_period: string
  test_records: number
  threshold: number
  baseline: { accuracy: number }
  model: {
    accuracy: number
    precision: number
    recall: number
    f1: number
    f2: number
  }
  roc_auc: number
  average_precision: number
  raw_brier: number
  calibrated_brier: number
  confusion_matrix: number[][]
  roc_curve: Record<string, number>[]
  precision_recall_curve: Record<string, number>[]
  calibration_curve: Record<string, number>[]
}

function ModelPerformance() {
  const [metrics, setMetrics] = useState<ModelMetrics | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    fetch('/api/model/metrics', {
      signal: controller.signal,
    })
      .then((response) => {
        if (!response.ok) throw new Error('Unable to load metrics')
        return response.json()
      })
      .then(setMetrics)
      .catch(() => {
        if (!controller.signal.aborted) {
          setError('Unable to load model performance')
        }
      })

    return () => controller.abort()
  }, [])

  if (error) return <p className="text-red-600">{error}</p>
  if (!metrics) return <p>Loading model performance...</p>

  const statistics = [
    {
      label: 'Model Accuracy',
      value: `${(metrics.model.accuracy * 100).toFixed(2)}%`,
    },
    {
      label: 'Default Recall',
      value: `${(metrics.model.recall * 100).toFixed(2)}%`,
    },
    {
      label: 'Default Precision',
      value: `${(metrics.model.precision * 100).toFixed(2)}%`,
    },
    {
      label: 'ROC-AUC',
      value: metrics.roc_auc.toFixed(3),
    },
  ]

  const curves = [
    {
      title: 'ROC Curve',
      data: metrics.roc_curve,
      x: 'fpr',
      y: 'tpr',
      xLabel: 'False Positive Rate',
      yLabel: 'True Positive Rate',
    },
    {
      title: 'Precision-Recall Curve',
      data: metrics.precision_recall_curve,
      x: 'recall',
      y: 'precision',
      xLabel: 'Recall',
      yLabel: 'Precision',
    },
    {
      title: 'Calibration Curve',
      data: metrics.calibration_curve,
      x: 'predicted',
      y: 'observed',
      xLabel: 'Predicted Probability',
      yLabel: 'Observed Frequency',
    },
  ]

  return (
    <section className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">

      <h3 className="text-xl font-semibold">
        Model Performance
      </h3>

      <p className="text-sm text-slate-500 mt-1">
        Model V{metrics.model_version} |
        Holdout: {metrics.test_period} |
        {' '}{metrics.test_records.toLocaleString()} test records
      </p>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 my-6">
        {statistics.map((stat) => (
          <div key={stat.label} className="bg-slate-50 rounded-xl p-5">
            <p className="text-sm text-slate-500">{stat.label}</p>
            <p className="text-2xl font-bold text-blue-700">
              {stat.value}
            </p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

        {curves.map((curve) => (
          <div key={curve.title} className="border border-slate-200 rounded-xl p-4">

            <h4 className="font-semibold mb-4">
              {curve.title}
            </h4>

            <ResponsiveContainer width="100%" height={260}>
              <LineChart
                data={curve.data}
                margin={{ top: 10, right: 15, bottom: 25, left: 15 }}
              >
                <CartesianGrid strokeDasharray="3 3" />

                <XAxis
                  dataKey={curve.x}
                  type="number"
                  domain={[0, 1]}
                  label={{
                    value: curve.xLabel,
                    position: 'insideBottom',
                    offset: -15,
                  }}
                />

                <YAxis
                  type="number"
                  domain={[0, 1]}
                  label={{
                    value: curve.yLabel,
                    angle: -90,
                    position: 'insideLeft',
                  }}
                />

                <Tooltip />

                <Line
                  type="linear"
                  dataKey={curve.y}
                  stroke="#2563eb"
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>

          </div>
        ))}

        <div className="border border-slate-200 rounded-xl p-4">
          <h4 className="font-semibold mb-4">
            Confusion Matrix
          </h4>

          <div className="grid grid-cols-2 gap-3">
            {metrics.confusion_matrix.flat().map((value, index) => (
              <div
                key={index}
                className={`rounded-lg p-5 text-center ${
                  index === 0 || index === 3
                    ? 'bg-green-50 text-green-800'
                    : 'bg-red-50 text-red-800'
                }`}
              >
                <p className="text-xs">
                  {['True Negative', 'False Positive',
                    'False Negative', 'True Positive'][index]}
                </p>
                <p className="text-2xl font-bold">
                  {value.toLocaleString()}
                </p>
              </div>
            ))}
          </div>
        </div>

      </div>

      <div className="mt-6 bg-slate-50 rounded-xl p-4 text-sm">
        <p>
          Baseline accuracy:
          {' '}{(metrics.baseline.accuracy * 100).toFixed(2)}%
        </p>
        <p>Raw Brier score: {metrics.raw_brier.toFixed(4)}</p>
        <p>Calibrated Brier score: {metrics.calibrated_brier.toFixed(4)}</p>
        <p>
          Classification threshold:
          {' '}{(metrics.threshold * 100).toFixed(0)}%
        </p>
      </div>

      <p className="text-xs text-slate-500 mt-4">
        Historical holdout evaluation. Not validated for contemporary
        lending decisions.
      </p>

    </section>
  )
}

export default ModelPerformance