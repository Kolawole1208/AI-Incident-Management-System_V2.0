import React, { useState } from 'react';

const IncidentItem = ({ incident, debugMode, isDebugExpanded, onToggleDebug }) => {
    const {
        incident_id, title, description, service_impacted, affected_users,
        status, severity, created_at,
        ai_category, ai_priority_score, ai_confidence, ai_suggested_solutions,
        _raw, _ai_analysis
    } = incident;

    const getSeverityColor = (sev) => {
        switch (sev) {
            case 'P1': case 'High': case 'Critical': case 'Urgent': return 'severity-p1';
            case 'P2': case 'Medium': case 'Major': return 'severity-p2';
            case 'P3': case 'Low': case 'Minor': case 'Normal': return 'severity-p3';
            case 'P4': case 'Info': return 'severity-p4';
            default: return 'severity-unknown';
        }
    };

    const formatSeverityForDisplay = (sev) => {
        const severityMap = {
            'P1': 'P1 (Critical)', 'P2': 'P2 (High)', 'P3': 'P3 (Medium)', 'P4': 'P4 (Low)',
            'Critical': 'P1 (Critical)', 'High': 'P2 (High)', 'Medium': 'P3 (Medium)', 'Low': 'P4 (Low)',
            'Major': 'P2 (High)', 'Minor': 'P3 (Medium)', 'Info': 'P4 (Low)', 'Urgent': 'P1 (Critical)', 'Normal': 'P3 (Medium)'
        };
        if (sev && sev.includes('(')) return sev;
        return severityMap[sev] || sev;
    };

    const getStatusIcon = (s) => {
        switch (s) {
            case 'reported': return '🚨';
            case 'open': return '🚨';
            case 'investigating': return '🔍';
            case 'resolved': return '✅';
            case 'closed': return '📁';
            default: return '❓';
        }
    };

    // Helper to visualize field availability for debug
    const getFieldAvailability = () => {
        const rawFields = [
            'id', 'title', 'description', 'status', 'priority', 'severity',
            'service_impacted', 'affected_users',
            'ai_category', 'ai_severity', 'ai_priority_score',
            'ai_confidence', 'ai_suggested_solutions', 'ai_analysis',
            'created_at', 'updated_at', 'incident_id'
        ];

        const available = rawFields.filter(field =>
            incident[field] !== undefined ||
            (incident._raw && incident._raw[field] !== undefined)
        );

        return { rawFields, available };
    };

    const { rawFields, available } = getFieldAvailability();

    return (
        <div className="incident-item">
            <div className="incident-header">
                <span className="incident-id">{incident_id}</span>
                <span className={`severity ${getSeverityColor(severity)}`}>
                    {formatSeverityForDisplay(severity)}
                </span>
                <span className="status">
                    {getStatusIcon(status)} {status}
                </span>
            </div>
            <h3>{title}</h3>
            <p className="incident-desc">
                {description ?
                    (description.length > 150 ? description.substring(0, 150) + '...' : description) :
                    'No description'}
            </p>
            {service_impacted && (
                <div className="service-impacted">
                    <small>🚨 Impacted: {service_impacted}</small>
                    {affected_users > 0 && (
                        <small style={{ marginLeft: '10px' }}>👥 Users: {affected_users}</small>
                    )}
                </div>
            )}
            <div className="incident-footer">
                <span className="category">
                    🏷️ {ai_category}
                    {ai_category === 'Uncategorized' && (
                        <small style={{ color: '#999', marginLeft: '5px' }}>(Default)</small>
                    )}
                </span>
                <span className="timestamp">
                    🕒 {created_at ? new Date(created_at).toLocaleString() : 'Unknown date'}
                </span>
                <span className="priority">
                    📊 Score: {ai_priority_score}
                </span>
                {ai_confidence && ai_confidence > 0 && (
                    <span className="confidence">
                        🤖 {Math.round(ai_confidence * 100)}% confident
                    </span>
                )}
            </div>
            {ai_suggested_solutions && ai_suggested_solutions.length > 0 && (
                <div className="solutions-preview">
                    <small>💡 {ai_suggested_solutions[0]}</small>
                </div>
            )}

            {/* Debug Section */}
            <div style={{ marginTop: '10px' }}>
                <button
                    onClick={() => onToggleDebug(incident_id)}
                    style={{
                        background: 'transparent',
                        border: '1px solid #ddd',
                        borderRadius: '4px',
                        padding: '4px 10px',
                        fontSize: '11px',
                        cursor: 'pointer',
                        color: '#666',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '5px'
                    }}
                >
                    <span>🔍</span>
                    <span>Debug Structure {isDebugExpanded ? '▲' : '▼'}</span>
                </button>

                {isDebugExpanded && (
                    <div style={{
                        marginTop: '10px',
                        padding: '15px',
                        backgroundColor: '#f8f9fa',
                        border: '1px solid #dee2e6',
                        borderRadius: '6px',
                        fontSize: '12px'
                    }}>
                        <h4 style={{ marginTop: 0, marginBottom: '10px', color: '#495057' }}>
                            Debug Information for {incident_id}
                        </h4>

                        {/* Field Availability */}
                        <div style={{ marginBottom: '15px' }}>
                            <strong>Field Availability:</strong>
                            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '5px', marginTop: '5px' }}>
                                {available.map(field => (
                                    <span key={field} style={{ background: '#e7f4e4', color: '#155724', padding: '2px 6px', borderRadius: '3px', fontSize: '11px' }}>
                                        {field}: ✓
                                    </span>
                                ))}
                                {rawFields.filter(f => !available.includes(f)).map(field => (
                                    <span key={field} style={{ background: '#f8d7da', color: '#721c24', padding: '2px 6px', borderRadius: '3px', fontSize: '11px' }}>
                                        {field}: ✗
                                    </span>
                                ))}
                            </div>
                        </div>

                        {/* Raw Data */}
                        <div>
                            <strong>Raw Data from API:</strong>
                            <pre style={{ backgroundColor: '#1a1a1a', color: '#f8f8f2', padding: '10px', borderRadius: '4px', overflow: 'auto', maxHeight: '300px', marginTop: '8px', fontSize: '10px' }}>
                                {JSON.stringify(_raw, null, 2)}
                            </pre>
                        </div>

                        {/* AI Analysis Data */}
                        {_ai_analysis && Object.keys(_ai_analysis).length > 0 && (
                            <div style={{ marginTop: '15px' }}>
                                <strong>AI Analysis Data:</strong>
                                <pre style={{ backgroundColor: '#0d3b66', color: '#fff', padding: '10px', borderRadius: '4px', overflow: 'auto', maxHeight: '200px', marginTop: '8px', fontSize: '11px' }}>
                                    {JSON.stringify(_ai_analysis, null, 2)}
                                </pre>
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
};

export default IncidentItem;
