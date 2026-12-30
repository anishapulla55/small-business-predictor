import { useState, type FormEvent } from 'react'

const initialData = {
    State: 'VA',
    BankState: 'VA',
    NAICS: 722511,
    ApprovalFY: '2006',
    Term: 84,
    NoEmp: 5,
    NewExist: 1,
    CreateJob: 2,
    RetainedJob: 5,
    FranchiseCode: 0,
    UrbanRural: 1,
    RevLineCr: 'N',
    LowDoc: 'N',
    DisbursementGross: 50000,
    GrAppv: 50000,
    SBA_Appv: 40000,
}

const labels: Record<string, string> = {
    State: 'Business State',
    BankState: 'Bank State',
    NAICS: 'Industry Code (NAICS)',
    ApprovalFY: 'Approval Fiscal Year',
    Term: 'Loan Term (Months)',
    NoEmp: 'Number of Employees',
    NewExist: 'Business Type (1 Existing, 2 New)',
    CreateJob: 'Jobs Created',
    RetainedJob: 'Jobs Retained',
    FranchiseCode: 'Franchise Code',
    UrbanRural: 'Location Type (0, 1, 2)',
    RevLineCr: 'Revolving Credit (Y/N)',
    LowDoc: 'Low Documentation (Y/N)',
    DisbursementGross: 'Disbursement Amount ($)',
    GrAppv: 'Approved Amount ($)',
    SBA_Appv: 'SBA Guaranteed Amount ($)',
}

interface PredictionResult {
    assessment_id: number
    prediction: number
    default_probability: number
    repayment_probability: number
    model_version: string
    decision_threshold: number
}

interface LoanFormProps {
    onAssessmentComplete: () => void
}

const selectOptions: Record<string, string[]> = {
    NewExist: ['1', '2'],
    UrbanRural: ['0', '1', '2'],
    RevLineCr: ['Y', 'N'],
    LowDoc: ['Y', 'N'],
}

const currencyFields = [
    'DisbursementGross',
    'GrAppv',
    'SBA_Appv',
]

function LoanForm({ onAssessmentComplete }: LoanFormProps) {
    const [loanData, setLoanData] = useState<Record<string, string>>(
        Object.fromEntries(
            Object.entries(initialData).map(([name, value]) => [
                name,
                String(value),
            ])
        )
    )

    const [result, setResult] = useState<PredictionResult | null>(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    function handleChange(name: string, value: string) {
        setLoanData((previous) => ({
            ...previous,
            [name]: value,
        }))
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault()

        setLoading(true)
        setError('')
        setResult(null)

        const payload = Object.fromEntries(
            Object.entries(loanData).map(([name, value]) => [
                name,
                typeof initialData[name as keyof typeof initialData] === 'number'
                    ? Number(value)
                    : value,
            ])
        )
        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(payload),
            })

            if (!response.ok) {
                throw new Error(`Assessment failed (${response.status})`)
            }

            const data = await response.json()
            setResult(data)
            onAssessmentComplete()

        } catch (err) {
            setError(
                err instanceof Error ? err.message : 'Unable to run assessment'
            )
        } finally {
            setLoading(false)
        }
    }

    return (
        <form
            onSubmit={handleSubmit}
            className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm"
        >
            <h3 className="text-xl font-semibold mb-1">
                New Loan Assessment
            </h3>

            <p className="text-sm text-slate-500 mb-6">
                Use synthetic data only. Do not enter real borrower or business
                information. This educational demo is not a lending decision tool.
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
                {Object.entries(loanData).map(([name, value]) => (
                    <div key={name}>
                        <label
                            htmlFor={name}
                            className="block text-sm font-medium mb-2"
                        >
                            {labels[name]}
                        </label>

                        {selectOptions[name] ? (
                            <select
                                id={name}
                                value={value}
                                required
                                onChange={(event) =>
                                    handleChange(name, event.target.value)
                                }
                                className="w-full border border-slate-300 rounded-lg px-3 py-2 bg-white"
                            >
                                {selectOptions[name].map((option) => (
                                    <option key={option} value={option}>
                                        {option}
                                    </option>
                                ))}
                            </select>
                        ) : (
                            <input
                                id={name}
                                type={
                                    typeof initialData[name as keyof typeof initialData] === 'number'
                                        ? 'number'
                                        : 'text'
                                }
                                step={currencyFields.includes(name) ? '0.01' : '1'}
                                min={name === 'Term' ? 1 : name === 'GrAppv' ? 0.01 : 0}
                                value={value}
                                required
                                onChange={(event) =>
                                    handleChange(name, event.target.value)
                                }
                                className="w-full border border-slate-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                            />
                        )}
                    </div>
                ))}
            </div>

            <button
                type="submit"
                disabled={loading}
                className="mt-6 bg-blue-700 hover:bg-blue-800 text-white px-6 py-3 rounded-lg font-medium transition disabled:opacity-50"
            >
                {loading ? 'Analyzing Loan...' : 'Run Assessment'}
            </button>

            {error && (
                <p className="mt-4 text-red-600">{error}</p>
            )}

            {result && (
                <div className="mt-8 border-t border-slate-200 pt-6">
                    <h3 className="text-xl font-semibold">
                        Assessment Results
                    </h3>

                    <p className="text-sm text-slate-500 mt-1">
                        Assessment #{result.assessment_id} |
                        Model V{result.model_version}
                    </p>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">

                        <div className="bg-green-50 rounded-xl p-5">
                            <p className="text-sm text-green-700">
                                Repayment Score
                            </p>
                            <p className="text-3xl font-bold text-green-700">
                                {(result.repayment_probability * 100).toFixed(2)}%
                            </p>
                        </div>

                        <div className="bg-red-50 rounded-xl p-5">
                            <p className="text-sm text-red-700">
                                Default Score
                            </p>
                            <p className="text-3xl font-bold text-red-700">
                                {(result.default_probability * 100).toFixed(2)}%
                            </p>
                        </div>

                    </div>

                    <p className="mt-4 font-medium">
                        Predicted outcome: {
                            result.prediction === 1 ? 'Paid in Full' : 'Default'
                        }
                    </p>

                    <p className="mt-2 text-xs text-slate-500">
                        Calibrated on historical loan data.
                        Classification threshold:
                        {' '}{(result.decision_threshold * 100).toFixed(0)}%.
                        Not intended for real-world lending decisions.
                    </p>
                </div>
            )}
        </form>
    )
}

export default LoanForm