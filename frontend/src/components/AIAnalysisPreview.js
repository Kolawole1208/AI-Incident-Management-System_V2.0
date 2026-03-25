import React from 'react';

const AIAnalysisPreview = ({ analysis, onClose }) => {
    if (!analysis || !analysis.analysis) return null;

    const { ai_category, ai_severity, ai_priority_score, ai_confidence, ai_suggested_solutions } = analysis.analysis;

    const getSeverityColor = (severity) => {
        switch (severity) {
            case 'P1':
            case 'High':
            case 'Critical':
            case 'Urgent':
                return 'severity-p1';
            case 'P2':
            case 'Medium':
            case 'Major':
                return 'severity-p2';
            case 'P3':
            case 'Low':
            case 'Minor':
            case 'Normal':
                return 'severity-p3';
            case 'P4':
            case 'Info':
                return 'severity-p4';
            default: return 'severity-unknown';
        }
    };

    const formatSeverityForDisplay = (severity) => {
        const severityMap = {
            'P1': 'P1 (Critical)',
            'P2': 'P2 (High)',
            'P3': 'P3 (Medium)',
            'P4': 'P4 (Low)',
            'Critical': 'P1 (Critical)',
            'High': 'P2 (High)',
            'Medium': 'P3 (Medium)',
            'Low': 'P4 (Low)',
            'Major': 'P2 (High)',
            'Minor': 'P3 (Medium)',
            'Info': 'P4 (Low)',
            'Urgent': 'P1 (Critical)',
            'Normal': 'P3 (Medium)'
        };

        if (severity && severity.includes('(')) {
            return severity;
        }

        return severityMap[severity] || severity;
    };

    return (
        <div className="card ai-analysis">
            <div className="analysis-header">
                <h2>🔮 AI Analysis Preview</h2>
                <button className="close-btn" onClick={onClose}>✕</button>
            </div>
            <div className="analysis-grid">
                <div className="analysis-item">
                    <strong>Category:</strong>
                    <span className="badge category">{ai_category || 'Uncategorized'}</span>
                    <small style={{ color: '#666', marginLeft: '5px' }}>
                        {ai_category && ai_category !== 'Uncategorized' ? '✅ AI Generated' : '⚠️ Using Default'}
                    </small>
                </div>
                <div className="analysis-item">
                    <strong>Severity:</strong>
                    <span className={`badge ${getSeverityColor(ai_severity)}`}>
                        {formatSeverityForDisplay(ai_severity || 'P3')}
                    </span>
                </div>
                <div className="analysis-item">
                    <strong>Priority Score:</strong>
                    <div className="score-bar">
                        <div
                            className="score-fill"
                            style={{ width: `${ai_priority_score || 50}%` }}
                        ></div>
                        <span className="score-text">{ai_priority_score || 50}/100</span>
                    </div>
                </div>
                <div className="analysis-item">
                    <strong>Confidence:</strong>
                    <span>{((ai_confidence || 0.85) * 100).toFixed(1)}%</span>
                </div>
            </div>

            {ai_suggested_solutions && ai_suggested_solutions.length > 0 ? (
                <>
                    <h3>💡 Suggested Solutions:</h3>
                    <ul className="solutions-list">
                        {ai_suggested_solutions.map((solution, idx) => (
                            <li key={idx}>{solution}</li>
                        ))}
                    </ul>
                </>
            ) : (
                <div style={{ color: '#999', fontStyle: 'italic' }}>
                    No AI-generated solutions available. The AI endpoint may not be fully configured.
                </div>
            )}

            <div style={{ marginTop: '15px', padding: '10px', backgroundColor: '#f5f5f5', borderRadius: '5px' }}>
                <strong>Note:</strong> The backend needs to store these AI fields to display them when refreshing the page.
            </div>
        </div>
    );
};

export default AIAnalysisPreview;
