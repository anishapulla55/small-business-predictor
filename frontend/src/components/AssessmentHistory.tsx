import { useEffect, useState } from 'react'
import PredictionExplanation from './PredictionExplanation'

interface Assessment {
    id: number
    model_version: string
    decision_threshold: number
    prediction: number
    default_probability: number
    repayment_probability: number
    created_at: string
    loan_data: {
        State: string
        GrAppv: number
    }

}

import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    CartesianGrid,
    ResponsiveContainer,
    PieChart,
    Pie,
    Cell,
    Legend,
} from 'recharts'

function AssessmentHistory() {
    const [assessments, setAssessments] = useState<Assessment[]>([])
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState('')
    const [selectedId, setSelectedId] = useState<number | null>(null)

    useEffect(() => {
        const controller = new AbortController()

        fetch('/api/assessments?limit=20', {
            signal: controller.signal,
        })
            .then((response) => {
                if (!response.ok) throw new Error('Unable to load history')
                return response.json()
            })
            .then((data) => {
                setAssessments(data)
                setLoading(false)
            })
            .catch(() => {
                if (!controller.signal.aborted) {
                    setError('Unable to load assessment history')
                    setLoading(false)
                }
            })

        return () => controller.abort()
    }, [])

    const currentAssessments = assessments.filter(
        (assessment) => assessment.model_version === '2.0'
    )

    const total = currentAssessments.length

    const predictedDefaults = currentAssessments.filter(
        (assessment) => assessment.prediction === 0
    ).length

    const averageDefaultScore = total > 0
        ? currentAssessments.reduce(
            (sum, assessment) => sum + assessment.default_probability,
            0
        ) / total
        : 0

    const chartData = [...currentAssessments].reverse().map((assessment) => ({
        name: `#${assessment.id}`,
        defaultScore: Number(
            (assessment.default_probability * 100).toFixed(2)
        ),
    }))

    const outcomeData = [
        { name: 'Paid in Full', value: total - predictedDefaults },
        { name: 'Default', value: predictedDefaults },
    ]

    const distributionData = [
        { range: '0–20%', count: 0 },
        { range: '20–40%', count: 0 },
        { range: '40–60%', count: 0 },
        { range: '60–80%', count: 0 },
        { range: '80–100%', count: 0 },
    ]

    currentAssessments.forEach((assessment) => {
        const index = Math.min(
            4,
            Math.floor(assessment.default_probability * 5)
        )
        distributionData[index].count++
    })

    return (
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-xl font-semibold mb-4">
                Assessment History
            </h3>

            {loading && <p>Loading assessments...</p>}
            {error && <p className="text-red-600">{error}</p>}

            {!loading && !error && assessments.length === 0 && (
                <p className="text-slate-500">No assessments yet.</p>
            )}

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">

                <div className="border border-slate-200 rounded-xl p-4">
                    <h4 className="font-semibold mb-4">
                        Predicted Outcomes
                    </h4>

                    <ResponsiveContainer width="100%" height={250}>
                        <PieChart>
                            <Pie
                                data={outcomeData}
                                dataKey="value"
                                nameKey="name"
                                innerRadius={55}
                                outerRadius={85}
                                paddingAngle={2}
                            >
                                <Cell fill="#16a34a" />
                                <Cell fill="#dc2626" />
                            </Pie>
                            <Tooltip />
                            <Legend />
                        </PieChart>
                    </ResponsiveContainer>
                </div>

                <div className="border border-slate-200 rounded-xl p-4">
                    <h4 className="font-semibold mb-4">
                        Default Score Distribution
                    </h4>

                    <ResponsiveContainer width="100%" height={250}>
                        <BarChart data={distributionData}>
                            <CartesianGrid strokeDasharray="3 3" vertical={false} />
                            <XAxis dataKey="range" />
                            <YAxis allowDecimals={false} />
                            <Tooltip />
                            <Bar
                                dataKey="count"
                                name="Assessments"
                                fill="#2563eb"
                                radius={[4, 4, 0, 0]}
                            />
                        </BarChart>
                    </ResponsiveContainer>
                </div>

            </div>

            {!loading && !error && total > 0 && (
                <div className="mb-8">

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">

                        <div className="bg-slate-50 rounded-xl p-5">
                            <p className="text-sm text-slate-500">
                                Recent Assessments
                            </p>
                            <p className="text-3xl font-bold">{total}</p>
                        </div>

                        <div className="bg-slate-50 rounded-xl p-5">
                            <p className="text-sm text-slate-500">
                                Predicted Defaults
                            </p>
                            <p className="text-3xl font-bold text-red-600">
                                {predictedDefaults}
                            </p>
                        </div>

                        <div className="bg-slate-50 rounded-xl p-5">
                            <p className="text-sm text-slate-500">
                                Average Default Score
                            </p>
                            <p className="text-3xl font-bold text-blue-700">
                                {(averageDefaultScore * 100).toFixed(1)}%
                            </p>
                        </div>

                    </div>

                    <h4 className="font-semibold mb-4">
                        Default Scores by Assessment
                    </h4>

                    <ResponsiveContainer width="100%" height={260}>
                        <BarChart data={chartData}>
                            <CartesianGrid strokeDasharray="3 3" vertical={false} />
                            <XAxis dataKey="name" />
                            <YAxis domain={[0, 100]} unit="%" />
                            <Tooltip />
                            <Bar
                                dataKey="defaultScore"
                                name="Default Score (%)"
                                fill="#2563eb"
                                radius={[4, 4, 0, 0]}
                            />
                        </BarChart>
                    </ResponsiveContainer>

                    <p className="text-xs text-slate-500 mt-2">
                        Statistics reflect Model V2.0 records among the latest
                        20 assessments. Scores are not observed default rates.
                    </p>

                </div>
            )}

            <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                    <thead className="bg-slate-100">
                        <tr>
                            {['ID', 'Model', 'State', 'Loan Amount', 'Prediction',
                                'Default Score', 'Date', 'Action'].map((heading) => (
                                    <th key={heading} className="p-3">
                                        {heading}
                                    </th>
                                ))}
                        </tr>
                    </thead>

                    <tbody>
                        {assessments.map((assessment) => (
                            <tr
                                key={assessment.id}
                                className="border-b border-slate-200"
                            >
                                <td className="p-3">#{assessment.id}</td>

                                <td className="p-3">
                                    V{assessment.model_version}
                                </td>

                                <td className="p-3">
                                    {assessment.loan_data.State}
                                </td>
                                <td className="p-3">
                                    ${assessment.loan_data.GrAppv.toLocaleString()}
                                </td>
                                <td className="p-3">
                                    {assessment.prediction === 1
                                        ? 'Paid in Full'
                                        : 'Default'}
                                </td>
                                <td className="p-3">
                                    {(assessment.default_probability * 100).toFixed(2)}%
                                </td>
                                <td className="p-3">
                                    {new Date(assessment.created_at).toLocaleDateString()}
                                </td>
                                <td className="p-3">
                                    {assessment.model_version === '2.0' ? (
                                        <button
                                            onClick={() => setSelectedId(assessment.id)}
                                            className="text-blue-700 font-medium hover:underline"
                                        >
                                            Explain
                                        </button>
                                    ) : (
                                        <span className="text-slate-400">Unavailable</span>
                                    )}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {selectedId !== null && (
                <PredictionExplanation
                    key={selectedId}
                    assessmentId={selectedId}
                />
            )}
        </div>
    )
}

export default AssessmentHistory
